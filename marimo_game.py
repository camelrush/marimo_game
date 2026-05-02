import pygame, sys, math, random

pygame.init()
W, H = 640, 360
screen = pygame.display.set_mode((W, H))
pygame.display.set_caption("まりもアクション！")
font = pygame.font.SysFont("msgothic,yugothic,ipagothic,applegothic", 24)
clk = pygame.time.Clock()

# ===== 設定 =====
GY      = 0.6
JUMP    = -13
SPEED   = 4
GROUND  = H - 60   # 地面のＹ座標
GOAL_X  = 1800     # ゴールのＸ座標
ENEMY_W = 28
ENEMY_H = 28
EGY     = GROUND + 40 - ENEMY_H  # 地面に立つ敵のＹ座標

# ===== マップをランダムに作る =====
def generate_map():
    segs   = [[0, 220]]   # スタート地点は必ず地面あり
    blocks = []
    x = 220
    while x < GOAL_X - 200:
        gap   = random.randint(70, 110)   # 谷（穴）の幅
        x    += gap
        seg_w = random.randint(130, 260)  # 地面の幅
        segs.append([x, seg_w])
        # 浮かびブロックをランダム配置
        for _ in range(random.randint(1, 3)):
            bx = x - gap + random.randint(0, gap + seg_w - 90)
            by = GROUND - random.randint(70, 140)
            bw = random.randint(70, 110)
            blocks.append([bx, by, bw, 20])
        x += seg_w
    segs.append([GOAL_X - 120, 220])  # ゴール地点も必ず地面あり
    return segs, blocks

# ===== 敵をランダムに配置 =====
def generate_enemies(segs, blocks):
    enemies = []
    # タイプ１：地面上のキノコ
    for gx, gw in segs[1:]:
        if gw > 100 and random.random() < 0.7:
            ex = gx + random.randint(10, gw - ENEMY_W - 10)
            enemies.append({
                "type": 1, "x": float(ex), "y": float(EGY), "vx": -2,
                "x_min": gx + 5, "x_max": gx + gw - ENEMY_W - 5, "alive": True,
            })
    # タイプ２：空中を飛ぶコウモリ
    used = []
    for _ in range(random.randint(3, 5)):
        for _ in range(10):
            bx = random.randint(300, GOAL_X - 300)
            if all(abs(bx - u) > 150 for u in used):
                used.append(bx)
                yb = float(random.randint(130, 210))
                enemies.append({
                    "type": 2, "x": float(bx), "y": yb, "y_base": yb,
                    "phase": random.uniform(0, math.pi * 2),
                    "vx": random.choice([-2, 2]),
                    "x_min": bx - 120, "x_max": bx + 120, "alive": True,
                })
                break
    return enemies

# ===== 地面セグメントの上にいるか判定 =====
def on_seg(px):
    left, right = px + 8, px + 24
    for gx, gw in ground_segs:
        if gx < right and gx + gw > left:
            return True
    return False

# ===== リセット =====
def reset():
    global px, py, vy, on_ground, camera_x, score, state
    global ground_segs, blocks, enemies
    px, py    = 80, GROUND
    vy        = 0
    on_ground = True
    camera_x  = 0
    score     = 0
    state     = "play"
    ground_segs, blocks = generate_map()
    enemies = generate_enemies(ground_segs, blocks)

reset()

# ===== メインループ =====
while True:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            pygame.quit(); sys.exit()
        if event.type == pygame.KEYDOWN:
            if event.key in (pygame.K_SPACE, pygame.K_w):
                if state == "play" and on_ground:
                    vy = JUMP; on_ground = False
            if event.key == pygame.K_r and state in ("over", "clear"):
                reset()

    if state == "play":
        keys = pygame.key.get_pressed()
        vx = 0
        if keys[pygame.K_a]: vx = -SPEED
        if keys[pygame.K_d]: vx =  SPEED

        vy += GY
        px += vx
        py += vy
        if px < 0: px = 0

        # 地面との当たり判定（穴のある場所では落ちる）
        on_ground = False
        if py >= GROUND and on_seg(px):
            py, vy, on_ground = GROUND, 0, True

        # ブロックとの当たり判定
        pr = pygame.Rect(px, py, 32, 40)
        for bx, by, bw, bh in blocks:
            if pr.colliderect(pygame.Rect(bx, by, bw, bh)):
                if py + 40 - vy <= by + 1 and vy >= 0:
                    py, vy, on_ground = by - 40, 0, True

        # 敵の移動
        for e in enemies:
            if not e["alive"]: continue
            e["x"] += e["vx"]
            if e["x"] <= e["x_min"]: e["x"] = e["x_min"]; e["vx"] *= -1
            if e["x"] >= e["x_max"]: e["x"] = e["x_max"]; e["vx"] *= -1
            if e["type"] == 2:
                e["phase"] += 0.06
                e["y"] = e["y_base"] + math.sin(e["phase"]) * 30

        # 敵との当たり判定
        pr = pygame.Rect(px, py, 32, 40)
        for e in enemies:
            if not e["alive"]: continue
            if pr.colliderect(pygame.Rect(int(e["x"]), int(e["y"]), ENEMY_W, ENEMY_H)):
                if vy > 0 and py + 40 - vy <= e["y"] + 4:
                    e["alive"] = False; vy = -8; score += 100
                else:
                    state = "over"

        camera_x = max(0, px - W // 3)
        score    = max(score, px // 10)
        if py > H + 100: state = "over"
        if px >= GOAL_X: state = "clear"

    # ===== 描画 =====
    screen.fill((135, 206, 235))

    # 雲
    for i in range(5):
        cx = (i * 220 - camera_x // 3) % (W + 120) - 60
        pygame.draw.ellipse(screen, (255, 255, 255), (cx,      50, 90, 35))
        pygame.draw.ellipse(screen, (255, 255, 255), (cx + 25, 35, 60, 35))

    # 地面セグメント（穴の部分は描画しない）
    for gx, gw in ground_segs:
        sx = gx - camera_x
        pygame.draw.rect(screen, (101, 67,  33), (sx, GROUND + 48, gw, 60))  # 土
        pygame.draw.rect(screen, ( 85, 150, 50), (sx, GROUND + 40, gw, 12))  # 草

    # ブロック
    for bx, by, bw, bh in blocks:
        sx = bx - camera_x
        pygame.draw.rect(screen, (160, 100,  50), (sx,          by, bw, bh))
        pygame.draw.rect(screen, ( 85, 150,  50), (sx,          by, bw,  6))
        pygame.draw.rect(screen, (200, 150,  80), (sx,          by,  3, bh))
        pygame.draw.rect(screen, (110,  60,  20), (sx + bw - 3, by,  3, bh))

    # 敵
    for e in enemies:
        if not e["alive"]: continue
        ex = int(e["x"]) - camera_x
        ey = int(e["y"])
        if e["type"] == 1:
            # キノコ（紫）
            pygame.draw.ellipse(screen, (180,  40, 180), (ex,      ey + 14, ENEMY_W,     14))
            pygame.draw.circle(screen,  (220,  80, 220), (ex + 14, ey + 10),               14)
            pygame.draw.circle(screen,  (255, 255, 255), (ex + 10, ey +  7),                3)
            pygame.draw.circle(screen,  (255, 255, 255), (ex + 18, ey +  7),                3)
            pygame.draw.circle(screen,  (  0,   0,   0), (ex + 11, ey +  7),                1)
            pygame.draw.circle(screen,  (  0,   0,   0), (ex + 19, ey +  7),                1)
        else:
            # コウモリ（オレンジ）
            wf = int(math.sin(e["phase"] * 2) * 6)
            pygame.draw.polygon(screen, (255, 140,   0), [
                (ex + 14, ey + 16), (ex,      ey +  8 + wf), (ex +  6, ey + 22)])
            pygame.draw.polygon(screen, (255, 140,   0), [
                (ex + 14, ey + 16), (ex + 28, ey +  8 + wf), (ex + 22, ey + 22)])
            pygame.draw.circle(screen, (255, 180,  50), (ex + 14, ey + 16), 10)
            pygame.draw.circle(screen, (255, 255, 255), (ex + 10, ey + 13),  3)
            pygame.draw.circle(screen, (255, 255, 255), (ex + 18, ey + 13),  3)
            pygame.draw.circle(screen, (  0,   0,   0), (ex + 11, ey + 13),  1)
            pygame.draw.circle(screen, (  0,   0,   0), (ex + 19, ey + 13),  1)

    # ゴール旗
    gx = GOAL_X - camera_x
    pygame.draw.rect(screen,    (150, 100, 50), (gx, GROUND - 80, 6, 120))
    pygame.draw.polygon(screen, (255,  50, 50), [
        (gx + 6, GROUND - 80), (gx + 40, GROUND - 63), (gx + 6, GROUND - 46)])

    # ===== プレイヤー（マリオ風）=====
    sx = px - camera_x
    # 帽子（赤・ブリム付き）
    pygame.draw.rect(screen,    (210,  30,  30), (sx + 3,  py,      26, 11))  # クラウン
    pygame.draw.rect(screen,    (210,  30,  30), (sx - 1,  py +  9, 34,  5))  # ブリム
    # 顔（肌色）
    pygame.draw.circle(screen,  (255, 210, 160), (sx + 16, py + 20), 13)
    pygame.draw.circle(screen,  (  0,   0,   0), (sx + 11, py + 17),  2)      # 目L
    pygame.draw.circle(screen,  (  0,   0,   0), (sx + 21, py + 17),  2)      # 目R
    pygame.draw.ellipse(screen, (120,  70,  20), (sx +  8, py + 22, 16,  6))  # ひげ
    # 体（赤シャツ＋青オーバーオール）
    pygame.draw.rect(screen,    (210,  30,  30), (sx + 7,  py + 28,  7,  8))  # 左そで
    pygame.draw.rect(screen,    (210,  30,  30), (sx + 18, py + 28,  7,  8))  # 右そで
    pygame.draw.rect(screen,    ( 40,  80, 200), (sx + 4,  py + 30, 24, 10))  # オーバーオール
    # 靴（こげ茶）
    pygame.draw.ellipse(screen, ( 80,  40,  10), (sx + 1,  py + 37, 14,  7))  # 左靴
    pygame.draw.ellipse(screen, ( 80,  40,  10), (sx + 17, py + 37, 14,  7))  # 右靴

    screen.blit(font.render(f"スコア: {score}", True, (255, 255, 255)), (10, 10))

    if state == "over":
        screen.blit(font.render("やられた！",     True, (255,  60, 60)), (255, 150))
        screen.blit(font.render("R でリスタート", True, (255,  60, 60)), (235, 190))
    if state == "clear":
        screen.blit(font.render("ゴール！ おめでとう！", True, (255, 220, 50)), (190, 150))
        screen.blit(font.render("R でリスタート",        True, (255, 220, 50)), (235, 190))

    pygame.display.flip()
    clk.tick(60)
