# まりもアクションゲームを作ろう！

## 目標

左右に動いてジャンプし、谷を越えながらゴールの旗を目指すゲームを作ります。
マップはリスタートのたびにランダムで変わります。
敵を上から踏むと倒せて点数がもらえます。

---

## 画面イメージ

![ゲーム画面](image.png)

- **プレイヤー**：マリオ風のキャラクター
- **キノコ**（紫）：地面をパトロールする敵
- **コウモリ**（オレンジ）：空中を上下しながら飛ぶ敵
- **旗**：ゴールの目印
- 谷に落ちるとゲームオーバー！旗にたどりつくとゴール！

---

## 遊び方

| キー | 動作 |
|:----:|:-----|
| A | 左へ移動 |
| D | 右へ移動 |
| W またはスペース | ジャンプ |
| R | リスタート（ゲームオーバー・クリア後） |

- 敵を**上から踏む**と倒せて **+100点**
- 敵に横や上からぶつかるとやられる

---

## 準備

ゲームを動かす前に、コマンドプロンプトで次を実行してください。

```
pip install pygame
```

---

## プログラム

```python
   1: import pygame, sys, math, random
   2:
   3: pygame.init()
   4: W, H = 640, 360
   5: screen = pygame.display.set_mode((W, H))
   6: pygame.display.set_caption("まりもアクション！")
   7: font = pygame.font.SysFont("msgothic,yugothic,ipagothic,applegothic", 24)
   8: clk = pygame.time.Clock()
   9:
  10: # ===== 設定 =====
  11: GY      = 0.6
  12: JUMP    = -13
  13: SPEED   = 4
  14: GROUND  = H - 60   # 地面のＹ座標
  15: GOAL_X  = 1800     # ゴールのＸ座標
  16: ENEMY_W = 28
  17: ENEMY_H = 28
  18: EGY     = GROUND + 40 - ENEMY_H  # 地面に立つ敵のＹ座標
  19:
  20: # ===== マップをランダムに作る =====
  21: def generate_map():
  22:     segs   = [[0, 220]]   # スタート地点は必ず地面あり
  23:     blocks = []
  24:     x = 220
  25:     while x < GOAL_X - 200:
  26:         gap   = random.randint(70, 110)   # 谷（穴）の幅
  27:         x    += gap
  28:         seg_w = random.randint(130, 260)  # 地面の幅
  29:         segs.append([x, seg_w])
  30:         # 浮かびブロックをランダム配置
  31:         for _ in range(random.randint(1, 3)):
  32:             bx = x - gap + random.randint(0, gap + seg_w - 90)
  33:             by = GROUND - random.randint(70, 140)
  34:             bw = random.randint(70, 110)
  35:             blocks.append([bx, by, bw, 20])
  36:         x += seg_w
  37:     segs.append([GOAL_X - 120, 220])  # ゴール地点も必ず地面あり
  38:     return segs, blocks
  39:
  40: # ===== 敵をランダムに配置 =====
  41: def generate_enemies(segs, blocks):
  42:     enemies = []
  43:     # タイプ１：地面上のキノコ
  44:     for gx, gw in segs[1:]:
  45:         if gw > 100 and random.random() < 0.7:
  46:             ex = gx + random.randint(10, gw - ENEMY_W - 10)
  47:             enemies.append({
  48:                 "type": 1, "x": float(ex), "y": float(EGY), "vx": -2,
  49:                 "x_min": gx + 5, "x_max": gx + gw - ENEMY_W - 5, "alive": True,
  50:             })
  51:     # タイプ２：空中を飛ぶコウモリ
  52:     used = []
  53:     for _ in range(random.randint(3, 5)):
  54:         for _ in range(10):
  55:             bx = random.randint(300, GOAL_X - 300)
  56:             if all(abs(bx - u) > 150 for u in used):
  57:                 used.append(bx)
  58:                 yb = float(random.randint(130, 210))
  59:                 enemies.append({
  60:                     "type": 2, "x": float(bx), "y": yb, "y_base": yb,
  61:                     "phase": random.uniform(0, math.pi * 2),
  62:                     "vx": random.choice([-2, 2]),
  63:                     "x_min": bx - 120, "x_max": bx + 120, "alive": True,
  64:                 })
  65:                 break
  66:     return enemies
  67:
  68: # ===== 地面セグメントの上にいるか判定 =====
  69: def on_seg(px):
  70:     left, right = px + 8, px + 24
  71:     for gx, gw in ground_segs:
  72:         if gx < right and gx + gw > left:
  73:             return True
  74:     return False
  75:
  76: # ===== リセット =====
  77: def reset():
  78:     global px, py, vy, on_ground, camera_x, score, state
  79:     global ground_segs, blocks, enemies
  80:     px, py    = 80, GROUND
  81:     vy        = 0
  82:     on_ground = True
  83:     camera_x  = 0
  84:     score     = 0
  85:     state     = "play"
  86:     ground_segs, blocks = generate_map()
  87:     enemies = generate_enemies(ground_segs, blocks)
  88:
  89: reset()
  90:
  91: # ===== メインループ =====
  92: while True:
  93:     for event in pygame.event.get():
  94:         if event.type == pygame.QUIT:
  95:             pygame.quit(); sys.exit()
  96:         if event.type == pygame.KEYDOWN:
  97:             if event.key in (pygame.K_SPACE, pygame.K_w):
  98:                 if state == "play" and on_ground:
  99:                     vy = JUMP; on_ground = False
 100:             if event.key == pygame.K_r and state in ("over", "clear"):
 101:                 reset()
 102:
 103:     if state == "play":
 104:         keys = pygame.key.get_pressed()
 105:         vx = 0
 106:         if keys[pygame.K_a]: vx = -SPEED
 107:         if keys[pygame.K_d]: vx =  SPEED
 108:
 109:         vy += GY
 110:         px += vx
 111:         py += vy
 112:         if px < 0: px = 0
 113:
 114:         # 地面との当たり判定（穴のある場所では落ちる）
 115:         on_ground = False
 116:         if py >= GROUND and on_seg(px):
 117:             py, vy, on_ground = GROUND, 0, True
 118:
 119:         # ブロックとの当たり判定
 120:         pr = pygame.Rect(px, py, 32, 40)
 121:         for bx, by, bw, bh in blocks:
 122:             if pr.colliderect(pygame.Rect(bx, by, bw, bh)):
 123:                 if py + 40 - vy <= by + 1 and vy >= 0:
 124:                     py, vy, on_ground = by - 40, 0, True
 125:
 126:         # 敵の移動
 127:         for e in enemies:
 128:             if not e["alive"]: continue
 129:             e["x"] += e["vx"]
 130:             if e["x"] <= e["x_min"]: e["x"] = e["x_min"]; e["vx"] *= -1
 131:             if e["x"] >= e["x_max"]: e["x"] = e["x_max"]; e["vx"] *= -1
 132:             if e["type"] == 2:
 133:                 e["phase"] += 0.06
 134:                 e["y"] = e["y_base"] + math.sin(e["phase"]) * 30
 135:
 136:         # 敵との当たり判定
 137:         pr = pygame.Rect(px, py, 32, 40)
 138:         for e in enemies:
 139:             if not e["alive"]: continue
 140:             if pr.colliderect(pygame.Rect(int(e["x"]), int(e["y"]), ENEMY_W, ENEMY_H)):
 141:                 if vy > 0 and py + 40 - vy <= e["y"] + 4:
 142:                     e["alive"] = False; vy = -8; score += 100
 143:                 else:
 144:                     state = "over"
 145:
 146:         camera_x = max(0, px - W // 3)
 147:         score    = max(score, px // 10)
 148:         if py > H + 100: state = "over"
 149:         if px >= GOAL_X: state = "clear"
 150:
 151:     # ===== 描画 =====
 152:     screen.fill((135, 206, 235))
 153:
 154:     # 雲
 155:     for i in range(5):
 156:         cx = (i * 220 - camera_x // 3) % (W + 120) - 60
 157:         pygame.draw.ellipse(screen, (255, 255, 255), (cx,      50, 90, 35))
 158:         pygame.draw.ellipse(screen, (255, 255, 255), (cx + 25, 35, 60, 35))
 159:
 160:     # 地面セグメント（穴の部分は描画しない）
 161:     for gx, gw in ground_segs:
 162:         sx = gx - camera_x
 163:         pygame.draw.rect(screen, (101, 67,  33), (sx, GROUND + 48, gw, 60))
 164:         pygame.draw.rect(screen, ( 85, 150, 50), (sx, GROUND + 40, gw, 12))
 165:
 166:     # ブロック
 167:     for bx, by, bw, bh in blocks:
 168:         sx = bx - camera_x
 169:         pygame.draw.rect(screen, (160, 100,  50), (sx,          by, bw, bh))
 170:         pygame.draw.rect(screen, ( 85, 150,  50), (sx,          by, bw,  6))
 171:         pygame.draw.rect(screen, (200, 150,  80), (sx,          by,  3, bh))
 172:         pygame.draw.rect(screen, (110,  60,  20), (sx + bw - 3, by,  3, bh))
 173:
 174:     # 敵
 175:     for e in enemies:
 176:         if not e["alive"]: continue
 177:         ex = int(e["x"]) - camera_x
 178:         ey = int(e["y"])
 179:         if e["type"] == 1:
 180:             # キノコ（紫）
 181:             pygame.draw.ellipse(screen, (180,  40, 180), (ex,      ey + 14, ENEMY_W,     14))
 182:             pygame.draw.circle(screen,  (220,  80, 220), (ex + 14, ey + 10),               14)
 183:             pygame.draw.circle(screen,  (255, 255, 255), (ex + 10, ey +  7),                3)
 184:             pygame.draw.circle(screen,  (255, 255, 255), (ex + 18, ey +  7),                3)
 185:             pygame.draw.circle(screen,  (  0,   0,   0), (ex + 11, ey +  7),                1)
 186:             pygame.draw.circle(screen,  (  0,   0,   0), (ex + 19, ey +  7),                1)
 187:         else:
 188:             # コウモリ（オレンジ）
 189:             wf = int(math.sin(e["phase"] * 2) * 6)
 190:             pygame.draw.polygon(screen, (255, 140,   0), [
 191:                 (ex + 14, ey + 16), (ex,      ey +  8 + wf), (ex +  6, ey + 22)])
 192:             pygame.draw.polygon(screen, (255, 140,   0), [
 193:                 (ex + 14, ey + 16), (ex + 28, ey +  8 + wf), (ex + 22, ey + 22)])
 194:             pygame.draw.circle(screen, (255, 180,  50), (ex + 14, ey + 16), 10)
 195:             pygame.draw.circle(screen, (255, 255, 255), (ex + 10, ey + 13),  3)
 196:             pygame.draw.circle(screen, (255, 255, 255), (ex + 18, ey + 13),  3)
 197:             pygame.draw.circle(screen, (  0,   0,   0), (ex + 11, ey + 13),  1)
 198:             pygame.draw.circle(screen, (  0,   0,   0), (ex + 19, ey + 13),  1)
 199:
 200:     # ゴール旗
 201:     gx = GOAL_X - camera_x
 202:     pygame.draw.rect(screen,    (150, 100, 50), (gx, GROUND - 80, 6, 120))
 203:     pygame.draw.polygon(screen, (255,  50, 50), [
 204:         (gx + 6, GROUND - 80), (gx + 40, GROUND - 63), (gx + 6, GROUND - 46)])
 205:
 206:     # ===== プレイヤー（マリオ風）=====
 207:     sx = px - camera_x
 208:     # 帽子（赤・ブリム付き）
 209:     pygame.draw.rect(screen,    (210,  30,  30), (sx + 3,  py,      26, 11))
 210:     pygame.draw.rect(screen,    (210,  30,  30), (sx - 1,  py +  9, 34,  5))
 211:     # 顔（肌色）
 212:     pygame.draw.circle(screen,  (255, 210, 160), (sx + 16, py + 20), 13)
 213:     pygame.draw.circle(screen,  (  0,   0,   0), (sx + 11, py + 17),  2)
 214:     pygame.draw.circle(screen,  (  0,   0,   0), (sx + 21, py + 17),  2)
 215:     pygame.draw.ellipse(screen, (120,  70,  20), (sx +  8, py + 22, 16,  6))
 216:     # 体（赤シャツ＋青オーバーオール）
 217:     pygame.draw.rect(screen,    (210,  30,  30), (sx + 7,  py + 28,  7,  8))
 218:     pygame.draw.rect(screen,    (210,  30,  30), (sx + 18, py + 28,  7,  8))
 219:     pygame.draw.rect(screen,    ( 40,  80, 200), (sx + 4,  py + 30, 24, 10))
 220:     # 靴（こげ茶）
 221:     pygame.draw.ellipse(screen, ( 80,  40,  10), (sx + 1,  py + 37, 14,  7))
 222:     pygame.draw.ellipse(screen, ( 80,  40,  10), (sx + 17, py + 37, 14,  7))
 223:
 224:     screen.blit(font.render(f"スコア: {score}", True, (255, 255, 255)), (10, 10))
 225:
 226:     if state == "over":
 227:         screen.blit(font.render("やられた！",     True, (255,  60, 60)), (255, 150))
 228:         screen.blit(font.render("R でリスタート", True, (255,  60, 60)), (235, 190))
 229:     if state == "clear":
 230:         screen.blit(font.render("ゴール！ おめでとう！", True, (255, 220, 50)), (190, 150))
 231:         screen.blit(font.render("R でリスタート",        True, (255, 220, 50)), (235, 190))
 232:
 233:     pygame.display.flip()
 234:     clk.tick(60)
```

---

## プログラムのポイント解説

### ランダムマップ生成
`generate_map()` 関数が、毎回ちがう谷・地面・ブロックを作ります。
`random.randint(a, b)` で a〜b のランダムな整数を作れます。

### 地面に穴（谷）がある
地面は `ground_segs`（セグメントのリスト）で管理しています。
`on_seg()` 関数でプレイヤーが地面の上にいるか調べ、穴の上では落ちます。

### 敵を踏む判定
`vy > 0`（落下中）のとき、かつ前のフレームでプレイヤーの足が敵の頭より上にあれば「踏んだ」と判定します。
それ以外の接触はやられます。

### コウモリの上下の動き
`math.sin(phase)` を使って、サインカーブで上下にゆれる動きを作っています。
`phase` を少しずつ増やすと、なめらかに波打ちます。

---

## 打ち込みの注意

| 注意 | 説明 |
|:-----|:-----|
| **スペース（空白）** | 行の始めのスペースは **半角スペース4つ** でそろえる |
| **全角・半角** | 英語・数字・記号は **半角** で入力する |
| **大文字・小文字** | `True` `False` `GROUND` など、大文字と小文字を間違えない |
| **カッコの形** | `( )` `[ ]` `{ }` を間違えない |
| **コロンを忘れずに** | `if` `for` `def` `while` の行の最後は `:` |

---

## 実行方法

ファイルを `marimo_game.py` という名前で保存して、次のコマンドで実行します。

```
python marimo_game.py
```

---

ゴールまでたどりついたら、`gap` や `seg_w` の数字を変えてマップをアレンジしてみよう！
