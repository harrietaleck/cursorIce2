/* Glitch Training Program — browser (JavaScript + Canvas) */

const WIDTH = 960;
const HEIGHT = 540;
const FPS = 60;
const TILE = 48;
const GROUND_Y = HEIGHT - 80;
const LEVEL_SCROLL_PX_PER_SEC = 180;
const SCENE_NAMES = ["Glitch Circus", "Abandoned Park", "Chaotic Beach"];
const SCENE_REWARD_KIND = ["coin", "ice_cream", "seashell"];
const REWARD_LABELS = { coin: "Coins", ice_cream: "Ice Cream", seashell: "Shells" };
const REWARD_SIZES = { coin: [32, 32], ice_cream: [30, 44], seashell: [36, 30] };
const LEVEL_TIMES = [60, 60, 60];

function levelPixelWidth(sceneIndex) {
  const seconds = LEVEL_TIMES[sceneIndex];
  return Math.max(WIDTH * 4, WIDTH + Math.floor(seconds * LEVEL_SCROLL_PX_PER_SEC));
}
const DAMAGE_BY_SCENE = [5, 8, 10];
const CRITICAL_HP = 5;

/** @param {{x:number,y:number,w:number,h:number}} rect */
function playerHasDropped(rect, screenHeight = HEIGHT) {
  return rect.y > screenHeight;
}

const canvas = document.getElementById("game");
const ctx = canvas.getContext("2d");
const keys = new Set();
const keysPressed = new Set();

const STATE = {
  LOADING: "loading",
  TITLE: "title",
  PLAYING: "playing",
  PAUSED: "paused",
  TRANSITION_L2: "t2",
  TRANSITION_L3: "t3",
  GAME_OVER: "over",
  GAME_WIN: "win",
  EXIT: "exit",
};

const ASSET_LIST = {
  bg_circus: "assets/bg_circus.png",
  bg_park: "assets/bg_park.png",
  bg_beach: "assets/bg_beach.png",
  bg_title: "assets/bg_title.png",
  tile_circus: "assets/tile_circus.png",
  tile_park: "assets/tile_park.png",
  tile_beach: "assets/tile_beach.png",
  player: "assets/player.png",
  player_crawl: "assets/player_crawl.png",
  jump_pad: "assets/jump_pad.png",
  balloon: "assets/balloon.png",
  hazard_rolling_ball: "assets/hazard_rolling_ball.png",
  hazard_bouncy_ball: "assets/hazard_bouncy_ball.png",
  hazard_cannonball: "assets/hazard_cannonball.png",
  hazard_juggling_pin: "assets/hazard_juggling_pin.png",
  hazard_trapeze: "assets/hazard_trapeze.png",
  hazard_bird: "assets/hazard_bird.png",
  hazard_squirrel: "assets/hazard_squirrel.png",
  hazard_crab: "assets/hazard_crab.png",
  hazard_burrow_crab: "assets/hazard_burrow_crab.png",
  hazard_beach_ball: "assets/hazard_beach_ball.png",
  hazard_coconut: "assets/hazard_coconut.png",
  hazard_laser: "assets/hazard_laser.png",
  hazard_puddle: "assets/hazard_puddle.png",
  hazard_quicksand: "assets/hazard_quicksand.png",
  hazard_soccer_ball: "assets/hazard_soccer_ball.png",
  hazard_falling_balloon: "assets/hazard_falling_balloon.png",
  reward_coin: "assets/reward_coin.png",
  reward_ice_cream: "assets/reward_ice_cream.png",
  reward_seashell: "assets/reward_seashell.png",
};

const BALLOON_W = 40;
const BALLOON_H = 52;
const SOCCER_W = 44;
const SOCCER_H = 44;

function drawFloatingBalloon(ctx, r) {
  const cx = r.x + r.w / 2;
  const bodyTop = r.y + 4;
  ctx.fillStyle = "#ff5a9a";
  ctx.beginPath();
  ctx.ellipse(cx, bodyTop + 17, 14, 17, 0, 0, Math.PI * 2);
  ctx.fill();
  ctx.fillStyle = "#ffb4dc";
  ctx.beginPath();
  ctx.ellipse(cx - 4, bodyTop + 12, 7, 6, 0, 0, Math.PI * 2);
  ctx.fill();
  ctx.strokeStyle = "#ddd";
  ctx.lineWidth = 2;
  ctx.beginPath();
  ctx.moveTo(cx, bodyTop + 34);
  ctx.lineTo(cx, r.y + r.h - 2);
  ctx.stroke();
}

function drawSoccerBall(ctx, r) {
  const cx = r.x + r.w / 2;
  const cy = r.y + r.h / 2;
  const rad = Math.min(r.w, r.h) / 2 - 2;
  ctx.fillStyle = "#fafafa";
  ctx.beginPath();
  ctx.arc(cx, cy, rad, 0, Math.PI * 2);
  ctx.fill();
  ctx.strokeStyle = "#181818";
  ctx.lineWidth = 2;
  ctx.stroke();
  ctx.fillStyle = "#181818";
  ctx.beginPath();
  ctx.moveTo(cx, cy - rad * 0.45);
  ctx.lineTo(cx - rad * 0.35, cy - rad * 0.12);
  ctx.lineTo(cx - rad * 0.2, cy + rad * 0.35);
  ctx.lineTo(cx + rad * 0.2, cy + rad * 0.35);
  ctx.lineTo(cx + rad * 0.35, cy - rad * 0.12);
  ctx.closePath();
  ctx.fill();
}

function loadImage(src) {
  return new Promise((resolve, reject) => {
    const img = new Image();
    img.onload = () => resolve(img);
    img.onerror = () => reject(new Error(`Failed: ${src}`));
    img.src = src;
  });
}

async function loadAssets() {
  const assets = {};
  const entries = Object.entries(ASSET_LIST);
  await Promise.all(
    entries.map(async ([key, path]) => {
      assets[key] = await loadImage(path);
    })
  );
  assets.backgrounds = [assets.bg_circus, assets.bg_park, assets.bg_beach];
  assets.tiles = [assets.tile_circus, assets.tile_park, assets.tile_beach];
  assets.hazards = {};
  assets.rewards = {};
  for (const [key, img] of Object.entries(assets)) {
    if (key.startsWith("hazard_")) assets.hazards[key.slice(7)] = img;
    if (key.startsWith("reward_")) assets.rewards[key.slice(7)] = img;
  }
  return assets;
}

function rectsOverlap(a, b) {
  return (
    a.x < b.x + b.w &&
    a.x + a.w > b.x &&
    a.y < b.y + b.h &&
    a.y + a.h > b.y
  );
}

class Player {
  constructor(x, y) {
    this.reset(x, y);
  }

  reset(x, y) {
    this.x = x;
    this.y = y;
    this.w = 32;
    this.h = 48;
    this.vx = 0;
    this.vy = 0;
    this.onGround = false;
    this.maxHp = 100;
    this.hp = 100;
    this.invincible = 0;
    this.dash = 0;
    this.dodge = 0;
    this.floatTimer = 0;
    this.crawling = false;
    this.facing = 1;
    this.speed = 220;
    this.jumpStrength = 420;
    this.gravity = 1400;
  }

  get rect() {
    const h = this.crawling ? 28 : 48;
    return { x: this.x, y: this.y, w: this.w, h };
  }

  tickTimers(dt) {
    this.invincible = Math.max(0, this.invincible - dt);
    this.dash = Math.max(0, this.dash - dt);
    this.dodge = Math.max(0, this.dodge - dt);
    this.floatTimer = Math.max(0, this.floatTimer - dt);
  }

  startDash() {
    if (this.dash <= 0 && this.dodge <= 0) {
      this.dash = 0.25;
      this.invincible = Math.max(this.invincible, 0.25);
    }
  }

  startDodge() {
    if (this.dodge <= 0 && this.dash <= 0) {
      this.dodge = 0.35;
      this.invincible = Math.max(this.invincible, 0.35);
    }
  }

  takeDamage(amount) {
    if (amount <= 0 || this.invincible > 0) return false;
    this.hp = Math.max(0, this.hp - amount);
    this.invincible = 0.8;
    return true;
  }
}

class Hazard {
  constructor(kind, x, y, w, h, damage, data = {}) {
    this.kind = kind;
    this.x = x;
    this.y = y;
    this.w = w;
    this.h = h;
    this.damage = damage;
    this.data = data;
    this.alive = true;
  }

  get rect() {
    return { x: this.x, y: this.y, w: this.w, h: this.h };
  }

  update(dt, level) {
    const levelW = level.pixelWidth;
    if (this.kind === "rolling_ball") {
      let vx = this.data.vx ?? 200 * (this.data.dir ?? 1);
      this.x += vx * dt;
      if (this.x < 0 || this.x + this.w > levelW) {
        this.data.dir = -(this.data.dir ?? 1);
        this.data.vx = -vx;
      }
    } else if (this.kind === "bouncy_ball") {
      const ground = HEIGHT - 80;
      let { vx = 0, vy = 0 } = this.data;
      vy += 600 * dt;
      this.x += vx * dt;
      this.y += vy * dt;
      if (this.x < 0) {
        this.x = 0;
        vx = Math.abs(vx) * 0.8;
      }
      if (this.x + this.w > levelW) {
        this.x = levelW - this.w;
        vx = -Math.abs(vx) * 0.8;
      }
      if (this.y + this.h >= ground) {
        this.y = ground - this.h;
        vy = -Math.abs(vy) * 0.65;
      }
      this.data.vx = vx;
      this.data.vy = vy;
    } else if (["juggling_pin", "squirrel", "crab"].includes(this.kind)) {
      let vx = this.data.vx ?? 0;
      if (this.kind === "squirrel" && Math.random() < 0.02) vx = -vx || 160;
      this.x += vx * dt;
      if (this.x < -120 || this.x > levelW + 120) this.alive = false;
    } else if (this.kind === "bird") {
      this.data.t = (this.data.t ?? 0) + dt;
      this.x += (this.data.vx ?? 0) * dt;
      this.y = (this.data.baseY ?? this.y) + Math.sin(this.data.t * 2) * 40;
      if (this.x < -120 || this.x > levelW + 120) this.alive = false;
    } else if (["cannonball", "coconut"].includes(this.kind)) {
      this.x += (this.data.vx ?? 0) * dt;
      this.data.vy = (this.data.vy ?? 0) + 900 * dt;
      this.y += this.data.vy * dt;
      if (this.y > HEIGHT + 200) this.alive = false;
    } else if (this.kind === "trapeze") {
      this.data.t = (this.data.t ?? 0) + dt;
      this.y = (this.data.baseY ?? this.y) + Math.sin(this.data.t * 2.5) * 30;
    } else if (this.kind === "falling_balloon") {
      const anchorY = this.data.anchorY ?? this.y + this.h / 2;
      this.data.anchorY = anchorY;
      this.data.t = (this.data.t ?? 0) + dt;
      this.y = anchorY - this.h / 2 + Math.sin(this.data.t * 2.2) * 26 + Math.sin(this.data.t * 5.3) * 8;
      let vx = this.data.vx ?? 58 * (this.data.dir ?? 1);
      this.x += vx * dt;
      if (this.x < 40 || this.x + this.w > levelW - 40) {
        this.data.dir = -(this.data.dir ?? 1);
        vx = Math.abs(vx) * this.data.dir;
        this.data.vx = vx;
      }
    } else if (this.kind === "beach_ball" || this.kind === "soccer_ball") {
      const ground = HEIGHT - 80;
      let vx = this.data.vx ?? 180 * (this.data.dir ?? 1);
      this.x += vx * dt;
      this.y = ground - this.h;
      if (this.x < 0 || this.x + this.w > levelW) {
        this.data.dir = -(this.data.dir ?? 1);
        vx = -vx;
        this.data.vx = vx;
      }
      if (this.kind === "beach_ball") {
        this.data.fuse = (this.data.fuse ?? 18) - dt;
        if (this.data.fuse <= 0) this.data.explode = true;
      }
    } else if (this.kind === "burrow_crab") {
      if (!this.data.emerged) {
        this.y += (this.data.vy ?? -120) * dt;
        const gy = HEIGHT - 80;
        if (this.y + this.h >= gy) {
          this.data.emerged = true;
          this.data.vy = 0;
          this.y = gy - this.h;
          this.data.vx = 190 * (this.data.dir ?? 1);
        }
      } else {
        this.x += (this.data.vx ?? 0) * dt;
      }
      if (this.x < -120 || this.x > levelW + 120) this.alive = false;
    }
  }
}

class Reward {
  constructor(kind, x, y) {
    this.kind = kind;
    const [w, h] = REWARD_SIZES[kind] || [32, 32];
    this.x = x;
    this.y = y;
    this.w = w;
    this.h = h;
    this.alive = true;
    this.t = 0;
    this.baseY = y;
    this.value = 10;
  }

  update(dt) {
    this.t += dt;
    this.y = this.baseY + Math.sin(this.t * 2.2) * 14;
  }

  get rect() {
    return { x: this.x, y: this.y, w: this.w, h: this.h };
  }
}

function drawRewardFallback(ctx, kind, r) {
  if (kind === "coin") {
    ctx.fillStyle = "#ffd43c";
    ctx.beginPath();
    ctx.arc(r.x + r.w / 2, r.y + r.h / 2, r.w / 2 - 2, 0, Math.PI * 2);
    ctx.fill();
    ctx.strokeStyle = "#c89620";
    ctx.stroke();
  } else if (kind === "ice_cream") {
    ctx.fillStyle = "#9a6a45";
    ctx.fillRect(r.x + r.w / 2 - 4, r.y + r.h - 16, 8, 14);
    ctx.fillStyle = "#ffaac8";
    ctx.beginPath();
    ctx.arc(r.x + r.w / 2, r.y + 14, 12, 0, Math.PI * 2);
    ctx.fill();
  } else if (kind === "seashell") {
    ctx.fillStyle = "#ffe8d8";
    ctx.beginPath();
    ctx.ellipse(r.x + r.w / 2, r.y + r.h / 2, r.w / 2 - 2, r.h / 2 - 4, 0, 0, Math.PI * 2);
    ctx.fill();
  }
}

class Level {
  constructor(sceneIndex, damage) {
    this.sceneIndex = sceneIndex;
    this.damage = damage;
    this.pixelWidth = levelPixelWidth(sceneIndex);
    this.solids = [];
    this.hazards = [];
    this.rewards = [];
    this.jumpPads = [];
    this.camera = { x: 0, y: 0 };
    this.time = 0;
    this.thunderFlash = 0;
    this.build();
  }

  addGround() {
    for (let x = 0; x < this.pixelWidth; x += TILE) {
      this.solids.push({ x, y: GROUND_Y, w: TILE, h: TILE });
    }
  }

  tilePlatformRun(startTile, count, y) {
    for (let i = 0; i < count; i++) {
      const x = (startTile + i) * TILE;
      if (x + TILE > this.pixelWidth) break;
      this.solids.push({ x, y, w: TILE, h: TILE });
    }
  }

  addReward(x, y) {
    const kind = SCENE_REWARD_KIND[this.sceneIndex];
    const [, h] = REWARD_SIZES[kind];
    if (y === undefined) y = HEIGHT - 130 - Math.floor(Math.random() * 120) - h;
    this.rewards.push(new Reward(kind, x, y));
  }

  scatterRewards(start, spacing) {
    for (let x = start; x < this.pixelWidth - 80; x += spacing) {
      this.addReward(x + Math.floor(Math.random() * 70 - 35));
    }
  }

  addFloatingBalloon(x) {
    const anchorY = HEIGHT - 150 - Math.floor(Math.random() * 190);
    const dir = Math.random() < 0.5 ? -1 : 1;
    this.hazards.push(
      new Hazard(
        "falling_balloon",
        x,
        anchorY - BALLOON_H / 2,
        BALLOON_W,
        BALLOON_H,
        Math.max(1, Math.floor(this.damage / 2)),
        { dir, anchorY, vx: (48 + Math.floor(Math.random() * 30)) * dir }
      )
    );
  }

  extendScrollingTerrain() {
    const chunkTiles = 24;
    const maxTile = Math.floor(this.pixelWidth / TILE);

    if (this.sceneIndex === 0) {
      const py = HEIGHT - 200;
      for (let c = 0; c < maxTile; c += chunkTiles) {
        if (c < 12) continue;
        this.tilePlatformRun(c + 4, 5, py);
        if (c % 48 === 0) {
          const tx = (c + 10) * TILE;
          if (tx < this.pixelWidth - 100) {
            this.jumpPads.push({ x: tx, y: HEIGHT - 120, w: 40, h: 16 });
          }
        }
        if (c % 36 === 12) {
          const tx = (c + 8) * TILE;
          const ty = HEIGHT - 260;
          if (tx < this.pixelWidth - 90) {
            this.hazards.push(new Hazard("trapeze", tx, ty, 90, 16, this.damage, { baseY: ty }));
          }
        }
        if (c % 42 === 6) {
          const rx = (c + 6) * TILE;
          if (rx < this.pixelWidth - 60) this.addReward(rx, HEIGHT - 200 - REWARD_SIZES.coin[1]);
        }
      }
    } else if (this.sceneIndex === 1) {
      const mid = HEIGHT - 170;
      for (let c = 0; c < maxTile; c += chunkTiles) {
        if (c < 8) continue;
        this.tilePlatformRun(c + 2, 4, mid);
        this.tilePlatformRun(c + 10, 3, mid - 24);
        if (c % 40 === 0) {
          const px = (c + 5) * TILE;
          if (px < this.pixelWidth - 120) {
            this.hazards.push(new Hazard("puddle", px, HEIGHT - 60, 100, 20, 0));
          }
        }
        if (c % 50 === 10) {
          const bx = (c + 7) * TILE;
          if (bx < this.pixelWidth - 40) this.addFloatingBalloon(bx);
        }
        if (c % 44 === 8) {
          const sx = (c + 4) * TILE;
          if (sx < this.pixelWidth - 60) {
            const dir = Math.random() < 0.5 ? -1 : 1;
            this.hazards.push(
              new Hazard("soccer_ball", sx, HEIGHT - 80 - SOCCER_H, SOCCER_W, SOCCER_H, this.damage, {
                dir,
                vx: 200 * dir,
              })
            );
          }
        }
        if (c % 38 === 14) {
          const rx = (c + 3) * TILE;
          if (rx < this.pixelWidth - 60) this.addReward(rx, HEIGHT - 190 - REWARD_SIZES.ice_cream[1]);
        }
      }
    } else {
      const laserY = [HEIGHT - 115, HEIGHT - 175, HEIGHT - 235];
      for (let c = 0; c < maxTile; c += chunkTiles) {
        if (c % 30 === 0) {
          const lx = c * TILE + 60;
          if (lx < this.pixelWidth - 120) {
            const ly = laserY[Math.floor(Math.random() * laserY.length)];
            this.hazards.push(new Hazard("laser", lx, ly, 90, 6, 3));
          }
        }
        if (c % 45 === 15) {
          const qx = c * TILE + 80;
          if (qx < this.pixelWidth - 140) {
            this.hazards.push(new Hazard("quicksand", qx, HEIGHT - 60, 120, 22, 0));
          }
        }
        if (c % 40 === 20) {
          const rx = (c + 5) * TILE;
          if (rx < this.pixelWidth - 60) this.addReward(rx, HEIGHT - 160 - REWARD_SIZES.seashell[1]);
        }
      }
    }
  }

  build() {
    this.addGround();
    if (this.sceneIndex === 0) this.buildCircus();
    else if (this.sceneIndex === 1) this.buildPark();
    else this.buildBeach();
    this.extendScrollingTerrain();
  }

  buildCircus() {
    const py = HEIGHT - 200;
    for (let i = 6; i <= 10; i++) this.solids.push({ x: i * TILE, y: py, w: TILE, h: TILE });
    this.hazards.push(new Hazard("rolling_ball", 80, HEIGHT - 120, 40, 40, this.damage, { dir: 1, vx: 200 }));
    for (let i = 0; i < 8; i++) {
      this.hazards.push(
        new Hazard(
          "bouncy_ball",
          120 + Math.random() * (this.pixelWidth - 240),
          HEIGHT - 108,
          28,
          28,
          Math.max(1, Math.floor(this.damage / 2)),
          { vx: (Math.random() - 0.5) * 200, vy: -200 - Math.random() * 120 }
        )
      );
    }
    this.jumpPads.push({ x: 260, y: HEIGHT - 120, w: 40, h: 16 });
    this.jumpPads.push({ x: 580, y: HEIGHT - 120, w: 40, h: 16 });
    this.hazards.push(new Hazard("trapeze", 520, HEIGHT - 260, 90, 16, this.damage, { baseY: HEIGHT - 260 }));
    this.hazards.push(new Hazard("trapeze", 760, HEIGHT - 270, 85, 14, this.damage, { baseY: HEIGHT - 270 }));
    this.hazards.push(new Hazard("rolling_ball", 1400, HEIGHT - 120, 40, 40, this.damage, { dir: -1, vx: -220 }));
    this.scatterRewards(200, 210);
  }

  buildPark() {
    const mid = HEIGHT - 170;
    for (let i = 3; i <= 6; i++) this.solids.push({ x: i * TILE, y: mid, w: TILE, h: TILE });
    for (let i = 20; i <= 24; i++) this.solids.push({ x: i * TILE, y: mid - 20, w: TILE, h: TILE });
    for (let x = 160; x < this.pixelWidth; x += 240) {
      this.addFloatingBalloon(x + Math.floor(Math.random() * 80 - 40));
    }
    for (let x = 220; x < this.pixelWidth; x += 340) {
      const dir = Math.random() < 0.5 ? -1 : 1;
      this.hazards.push(
        new Hazard("soccer_ball", x, HEIGHT - 80 - SOCCER_H, SOCCER_W, SOCCER_H, this.damage, {
          dir,
          vx: (175 + Math.floor(Math.random() * 60)) * dir,
        })
      );
    }
    [260, 450, 720, 1050].forEach((px) => {
      this.hazards.push(new Hazard("puddle", px, HEIGHT - 60, 100, 20, 0));
    });
    this.scatterRewards(180, 220);
  }

  buildBeach() {
    const laserY = [HEIGHT - 115, HEIGHT - 175, HEIGHT - 235];
    laserY.forEach((ly, row) => {
      for (let col = 0; col < 8 + row * 2; col++) {
        const x = 80 + col * 140;
        this.hazards.push(new Hazard("laser", x, ly, 90, 6, 3));
      }
    });
    this.hazards.push(new Hazard("quicksand", 180, HEIGHT - 60, 120, 22, 0));
    this.hazards.push(new Hazard("quicksand", 620, HEIGHT - 60, 140, 22, 0));
    for (let x = 300; x < this.pixelWidth; x += 350) {
      const side = Math.floor(x / 350) % 2 === 0 ? 1 : -1;
      const size = [48, 56, 64][Math.floor(Math.random() * 3)];
      this.hazards.push(
        new Hazard("beach_ball", x, HEIGHT - 80 - size, size, size, 12, {
          dir: side,
          vx: 170 * side,
          fuse: 20,
        })
      );
    }
    this.scatterRewards(220, 230);
  }

  spawnCircus(player) {
    if (Math.random() < 0.02) {
      const side = Math.random() < 0.5 ? -1 : 1;
      this.hazards.push(
        new Hazard("juggling_pin", side < 0 ? -60 : this.pixelWidth + 60, player.y - 20, 18, 36, this.damage, {
          vx: 260 * side,
        })
      );
    }
    if (Math.random() < 0.005) {
      const side = Math.random() < 0.5 ? 1 : -1;
      this.hazards.push(
        new Hazard("cannonball", side > 0 ? 80 : this.pixelWidth - 80, HEIGHT - 160, 32, 32, this.damage, {
          vx: 180 * side,
          vy: -450,
        })
      );
    }
  }

  spawnPark() {
    if (Math.random() < 0.012) {
      const side = Math.random() < 0.5 ? 1 : -1;
      this.hazards.push(
        new Hazard("squirrel", side > 0 ? -80 : this.pixelWidth + 80, HEIGHT - 120, 40, 24, this.damage, { vx: 160 * side })
      );
    }
    if (Math.random() < 0.012) {
      const side = Math.random() < 0.5 ? 1 : -1;
      this.hazards.push(
        new Hazard("bird", side > 0 ? -80 : this.pixelWidth + 80, HEIGHT - 260, 40, 22, this.damage, {
          vx: 200 * side,
          baseY: HEIGHT - 260,
        })
      );
    }
    if (Math.random() < 0.02) {
      const x = 80 + Math.floor(Math.random() * Math.max(1, this.pixelWidth - 160));
      this.addFloatingBalloon(x);
    }
    if (Math.random() < 0.016) {
      const side = Math.random() < 0.5 ? 1 : -1;
      this.hazards.push(
        new Hazard("soccer_ball", side > 0 ? -70 : this.pixelWidth - SOCCER_W, HEIGHT - 80 - SOCCER_H, SOCCER_W, SOCCER_H, this.damage, {
          dir: side,
          vx: 210 * side,
        })
      );
    }
  }

  spawnBeach(player) {
    if (Math.random() < 0.012) {
      const side = Math.random() < 0.5 ? 1 : -1;
      this.hazards.push(
        new Hazard("crab", side > 0 ? -80 : this.pixelWidth + 80, HEIGHT - 120, 42, 26, this.damage, { vx: 190 * side })
      );
    }
    if (Math.random() < 0.012) {
      const x = Math.max(40, Math.min(this.pixelWidth - 40, player.x + (Math.random() - 0.5) * 280));
      this.hazards.push(new Hazard("coconut", x, -40, 26, 26, this.damage, { vy: 0 }));
    }
    if (Math.random() < 0.022) {
      const side = Math.random() < 0.5 ? 1 : -1;
      const size = [48, 56, 64][Math.floor(Math.random() * 3)];
      this.hazards.push(
        new Hazard("beach_ball", side > 0 ? -90 : this.pixelWidth - size, HEIGHT - 80 - size, size, size, 12, {
          dir: side,
          vx: 175 * side,
          fuse: 18,
        })
      );
    }
  }

  update(dt, player, game) {
    this.time += dt;
    if (this.sceneIndex === 0) this.spawnCircus(player);
    else if (this.sceneIndex === 1) this.spawnPark();
    else this.spawnBeach(player);

    for (const h of this.hazards) if (h.alive) h.update(dt, this);

    for (const h of this.hazards) {
      if (h.kind === "beach_ball" && h.data.explode) {
        game.timeLeft = Math.max(0, game.timeLeft - 12);
        h.alive = false;
      }
    }
    this.hazards = this.hazards.filter((h) => h.alive);

    for (const r of this.rewards) {
      if (!r.alive) continue;
      r.update(dt);
      if (rectsOverlap(player.rect, r.rect)) {
        r.alive = false;
        game.score += r.value;
        game.rewardCounts[r.kind] = (game.rewardCounts[r.kind] || 0) + 1;
        game.levelRewardCount += 1;
      }
    }
    this.rewards = this.rewards.filter((r) => r.alive);

    const pr = player.rect;
    for (const h of this.hazards) {
      if (!h.alive || !rectsOverlap(pr, h.rect)) continue;
      if (h.kind === "trapeze" && (player.crawling || player.dodge > 0)) continue;
      if (h.kind === "puddle" || h.kind === "quicksand") {
        player.vx *= 0.4;
        if (h.kind === "quicksand") player.vy *= 0.6;
        continue;
      }
      if (h.kind === "laser") {
        if (player.takeDamage(h.damage)) game.onObstacleHit();
        h.alive = false;
        continue;
      }
      if (h.kind === "beach_ball") {
        if (player.takeDamage(h.damage)) game.onObstacleHit();
        game.timeLeft = Math.max(0, game.timeLeft - 12);
        h.alive = false;
        continue;
      }
      if (player.takeDamage(h.damage)) game.onObstacleHit();
      if (
        ![
          "rolling_ball",
          "bouncy_ball",
          "trapeze",
          "puddle",
          "quicksand",
          "falling_balloon",
          "soccer_ball",
          "beach_ball",
        ].includes(h.kind)
      ) {
        h.alive = false;
      }
    }

    if (this.sceneIndex === 0) {
      for (const pad of this.jumpPads) {
        if (rectsOverlap(player.rect, pad) && player.vy > 0) {
          player.vy = -player.jumpStrength * 1.25;
        }
      }
    }
  }

  updateCamera(player) {
    let target = player.x + player.w / 2 - WIDTH / 2;
    target = Math.max(0, Math.min(target, this.pixelWidth - WIDTH));
    this.camera.x += (target - this.camera.x) * 0.1;
  }
}

class Game {
  constructor(assets) {
    this.assets = assets;
    this.state = STATE.TITLE;
    this.sceneIndex = 0;
    this.player = new Player(80, HEIGHT - 180);
    this.level = null;
    this.timeLeft = LEVEL_TIMES[0];
    this.score = 0;
    this.rewardCounts = { coin: 0, ice_cream: 0, seashell: 0 };
    this.levelRewardCount = 0;
    this.message = "";
    this.msgTimer = 0;
    this.tipCount = 0;
    this.transitionTimer = 0;
    this.levelDuration = LEVEL_TIMES[0];
    this.hitFlashTimer = 0;
    this.obstacleFlashTimer = 0;
    this.resetScene();
  }

  get damage() {
    return DAMAGE_BY_SCENE[this.sceneIndex];
  }

  say(text, duration = 5) {
    this.message = text.slice(0, 76);
    this.msgTimer = duration;
  }

  handlePlayerFall() {
    if (typeof this.onPlayerDrop === "function") {
      this.onPlayerDrop();
      return;
    }
    this.player.reset(80, HEIGHT - 180);
    this.player.hp = Math.max(0, this.player.hp - 8);
    this.say("You fell! Respawned — survive until the timer ends.", 3);
  }

  quitOnPlayerDrop() {
    this.handlePlayerFall();
  }

  onObstacleHit() {
    this.hitFlashTimer = 1.4;
    this.obstacleFlashTimer = 1.4;
  }

  resetScene() {
    this.levelDuration = LEVEL_TIMES[this.sceneIndex];
    this.level = new Level(this.sceneIndex, this.damage);
    this.player.reset(80, HEIGHT - 180);
    this.timeLeft = this.levelDuration;
    this.levelRewardCount = 0;
    this.hitFlashTimer = 0;
    this.obstacleFlashTimer = 0;
    const tips = [
      "Level 1: Circus — collect coins. Jump (Space) or crawl (C) under trapezes.",
      "Level 2: Park — collect ice cream while dodging hazards.",
      "Level 3: Beach — collect seashells. Dodge lasers.",
    ];
    this.say(tips[this.sceneIndex]);
  }

  resetGame() {
    this.sceneIndex = 0;
    this.score = 0;
    this.rewardCounts = { coin: 0, ice_cream: 0, seashell: 0 };
    this.levelRewardCount = 0;
    this.tipCount = 0;
    this.resetScene();
    this.say("Survive until the timer ends. Fall off = GAME OVER.");
  }

  handleTip() {
    this.tipCount++;
    const pools = [
      ["Collect gold coins for points.", "Crawl under trapezes with C.", "R = dash, S = dodge."],
      ["Ice cream pickups are treasure.", "Puddles slow you down.", "Birds move in waves."],
      ["Seashells are worth collecting.", "Lasers break on contact.", "Don't stand in quicksand."],
    ];
    this.say(pools[this.sceneIndex][Math.floor(Math.random() * 3)]);
    if (this.tipCount % 2 === 0 && this.player.hp < this.player.maxHp) {
      this.player.hp = Math.min(this.player.maxHp, this.player.hp + 15);
      this.say("Bonus +15 HP from the narrator.", 4);
    }
  }

  updatePlaying(dt) {
    this.timeLeft -= dt;
    if (this.msgTimer > 0) this.msgTimer -= dt;
    this.hitFlashTimer = Math.max(0, this.hitFlashTimer - dt);
    this.obstacleFlashTimer = Math.max(0, this.obstacleFlashTimer - dt);

    this.player.tickTimers(dt);
    this.player.crawling = keys.has("c");

    let move = 0;
    if (keys.has("a") || keys.has("arrowleft")) {
      move -= 1;
      this.player.facing = -1;
    }
    if (keys.has("d") || keys.has("arrowright")) {
      move += 1;
      this.player.facing = 1;
    }
    this.player.vx = move * this.player.speed;

    const jumpPressed =
      keysPressed.has(" ") ||
      keysPressed.has("space") ||
      keysPressed.has("w") ||
      keysPressed.has("arrowup");
    if (jumpPressed && this.player.onGround) {
      this.player.vy = -this.player.jumpStrength;
      this.player.onGround = false;
    }
    if (keys.has("arrowdown")) {
      this.player.vy = Math.max(this.player.vy, 520);
    }
    if (keysPressed.has("r")) this.player.startDash();
    if (keysPressed.has("s")) this.player.startDodge();
    if (keysPressed.has("e")) this.handleTip();

    if (this.player.dash > 0) this.player.vx = this.player.facing * this.player.speed * 3;
    if (this.player.dodge > 0) this.player.vx *= 0.4;

    if (this.player.floatTimer > 0) this.player.vy -= this.player.gravity * 0.6 * dt;
    else this.player.vy += this.player.gravity * dt;

    this.player.x += this.player.vx * dt;
    this.player.y += this.player.vy * dt;

    this.player.x = Math.max(0, Math.min(this.player.x, this.level.pixelWidth - this.player.w));

    const p = this.player;
    const pr = p.rect;
    p.onGround = false;
    for (const s of this.level.solids) {
      if (!rectsOverlap(pr, s)) continue;
      if (p.vy > 0 && pr.y + pr.h - 1 <= s.y + 2) {
        p.y = s.y - pr.h;
        p.vy = 0;
        p.onGround = true;
      } else if (p.vy < 0) {
        p.y = s.y + s.h;
        p.vy = 0;
      }
    }

    this.level.update(dt, this.player, this);
    this.level.updateCamera(this.player);

    if (playerHasDropped(this.player.rect)) {
      this.handlePlayerFall();
    }

    if (this.timeLeft <= 0) {
      if (this.sceneIndex < 2) {
        this.sceneIndex += 1;
        this.resetScene();
        this.say(`Time's up — entering ${SCENE_NAMES[this.sceneIndex]}. Keep going!`);
      } else if (this.player.hp < CRITICAL_HP) {
        this.state = STATE.GAME_OVER;
        this.say("Time's up with critical HP. Training failed.");
      } else {
        this.state = STATE.GAME_WIN;
        this.say("You survived all three levels!");
      }
    }
  }

  drawSprite(img, x, y, w, h, flip = false) {
    if (!img) return;
    ctx.save();
    if (flip) {
      ctx.translate(x + w, y);
      ctx.scale(-1, 1);
      ctx.drawImage(img, 0, 0, w, h);
    } else {
      ctx.drawImage(img, x, y, w, h);
    }
    ctx.restore();
  }

  drawPlaying() {
    const cam = this.level.camera;
    const scene = this.sceneIndex;
    const bg = this.assets.backgrounds[scene];
    const parallax = Math.floor(cam.x * 0.28);
    const bw = bg.width;
    let bx = -(parallax % bw);
    while (bx < WIDTH) {
      ctx.drawImage(bg, bx, 0);
      bx += bw;
    }

    const tile = this.assets.tiles[scene];
    for (const s of this.level.solids) {
      const r = { x: s.x - cam.x, y: s.y, w: s.w, h: s.h };
      if (r.right < -TILE || r.left > WIDTH + TILE) continue;
      if (r.y < HEIGHT - 40) {
        ctx.drawImage(tile, r.x, r.y, r.w, r.h);
      } else {
        ctx.fillStyle = "#6a7a9a";
        ctx.fillRect(r.x, r.y, r.w, r.h);
      }
    }

    if (scene === 0) {
      for (const pad of this.level.jumpPads) {
        const r = { x: pad.x - cam.x, y: pad.y };
        ctx.drawImage(this.assets.jump_pad, r.x, r.y, pad.w, pad.h);
      }
    }

    for (const h of this.level.hazards) {
      const img = this.assets.hazards[h.kind];
      const r = { x: h.x - cam.x, y: h.y, w: h.w, h: h.h };
      if (r.right < -80 || r.left > WIDTH + 80) continue;
      if (h.kind === "falling_balloon") {
        if (img) ctx.drawImage(img, r.x, r.y, r.w, r.h);
        else if (this.assets.balloon) ctx.drawImage(this.assets.balloon, r.x, r.y, r.w, r.h);
        else drawFloatingBalloon(ctx, r);
      } else if (h.kind === "soccer_ball") {
        if (img) ctx.drawImage(img, r.x, r.y, r.w, r.h);
        else drawSoccerBall(ctx, r);
      } else if (img) ctx.drawImage(img, r.x, r.y, r.w, r.h);
      else {
        ctx.fillStyle = "#f55";
        ctx.fillRect(r.x, r.y, r.w, r.h);
      }
    }

    for (const r of this.level.rewards) {
      const rr = { x: r.x - cam.x, y: r.y, w: r.w, h: r.h };
      if (rr.right < -40 || rr.left > WIDTH + 40) continue;
      const img = this.assets.rewards?.[r.kind];
      if (img) ctx.drawImage(img, rr.x, rr.y, rr.w, rr.h);
      else drawRewardFallback(ctx, r.kind, rr);
    }

    const pr = this.player.rect;
    const px = pr.x - cam.x;
    const sprite = this.player.crawling ? this.assets.player_crawl : this.assets.player;
    const blink = this.player.invincible > 0 && Math.floor(this.player.invincible * 20) % 2;
    if (!blink) {
      this.drawSprite(sprite, px, pr.y + pr.h - (this.player.crawling ? 28 : 48), pr.w, this.player.crawling ? 28 : 48, this.player.facing < 0);
    }

    this.drawHud();
    if (this.message && this.msgTimer > 0) {
      ctx.fillStyle = "rgba(5,5,25,0.9)";
      ctx.fillRect(0, HEIGHT - 72, WIDTH, 72);
      ctx.fillStyle = "#e8e8ff";
      ctx.font = "16px Consolas, monospace";
      ctx.fillText("NARRATOR: " + this.message, 16, HEIGHT - 40);
    }
  }

  drawHud() {
    const p = this.player;
    const barW = 300;
    const barH = 22;
    const x = 20;
    const highlight = this.hitFlashTimer > 0 || this.obstacleFlashTimer > 0;

    ctx.fillStyle = "#a0d8ff";
    ctx.font = "16px Consolas, monospace";
    ctx.fillText("SURVIVAL", x, 28);
    const survY = 34;
    const survived = Math.max(0, this.levelDuration - this.timeLeft);
    const survRatio = Math.min(1, survived / Math.max(1, this.levelDuration));
    ctx.fillStyle = "#232338";
    ctx.fillRect(x, survY, barW, barH);
    ctx.fillStyle = "#46beff";
    ctx.fillRect(x, survY, barW * survRatio, barH);
    if (highlight) {
      ctx.strokeStyle = "#ffdc64";
      ctx.lineWidth = 2;
      ctx.strokeRect(x, survY, barW, barH);
    }

    ctx.fillStyle = highlight ? "#ff9999" : "#ffc8c8";
    ctx.fillText("HEALTH", x, survY + 38);
    const hpY = survY + 44;
    const hpRatio = Math.max(0, Math.min(1, p.hp / p.maxHp));
    ctx.fillStyle = "#232338";
    ctx.fillRect(x, hpY, barW, barH);
    ctx.fillStyle =
      this.hitFlashTimer > 0 && Math.floor(this.hitFlashTimer * 8) % 2
        ? "#ff4444"
        : hpRatio > 0.5
          ? "#50dc64"
          : "#e09040";
    ctx.fillRect(x, hpY, barW * hpRatio, barH);
    ctx.strokeStyle = highlight ? "#ffdc64" : "#464670";
    ctx.lineWidth = 2;
    ctx.strokeRect(x, hpY, barW, barH);
    ctx.fillStyle = "#f5f5ff";
    ctx.font = "16px Consolas, monospace";
    ctx.fillText(`${Math.floor(p.hp)} / ${p.maxHp}`, x + barW - 72, hpY + 16);

    const sec = Math.max(0, Math.ceil(this.timeLeft));
    const mins = Math.floor(sec / 60);
    const secs = sec % 60;
    ctx.font = "bold 28px Consolas, monospace";
    ctx.fillText(`${mins}:${secs.toString().padStart(2, "0")}`, WIDTH / 2 - 40, 40);
    if (highlight) {
      ctx.fillStyle = "#ff6666";
      ctx.font = "bold 16px Consolas, monospace";
      ctx.fillText("OBSTACLE HIT!", WIDTH / 2 - 56, 68);
    }
    ctx.font = "16px Consolas, monospace";
    ctx.fillStyle = "#dce0ff";
    ctx.fillText(SCENE_NAMES[this.sceneIndex], x, hpY + 36);
    ctx.fillText(`Points: ${this.score}`, x, hpY + 56);

    const panelX = WIDTH - 208;
    const panelY = 10;
    ctx.fillStyle = "rgba(12,12,32,0.92)";
    ctx.strokeStyle = "#5a5a96";
    ctx.lineWidth = 2;
    ctx.beginPath();
    ctx.roundRect(panelX, panelY, 196, 108, 8);
    ctx.fill();
    ctx.stroke();
    ctx.fillStyle = "#ffe68c";
    ctx.font = "bold 14px Consolas, monospace";
    ctx.textAlign = "left";
    ctx.fillText("REWARDS", panelX + 12, panelY + 22);
    let ry = panelY + 44;
    for (const kind of SCENE_REWARD_KIND) {
      const img = this.assets.rewards?.[kind];
      if (img) ctx.drawImage(img, panelX + 10, ry - 14, 20, 20);
      const active = SCENE_REWARD_KIND[this.sceneIndex] === kind;
      ctx.fillStyle = active ? "#ffffb4" : "#d0d4ff";
      ctx.font = "14px Consolas, monospace";
      ctx.fillText(`${REWARD_LABELS[kind]}: ${this.rewardCounts[kind] || 0}`, panelX + 36, ry);
      ry += 22;
    }
    const cur = REWARD_LABELS[SCENE_REWARD_KIND[this.sceneIndex]];
    ctx.fillStyle = "#a0ffc8";
    ctx.font = "12px Consolas, monospace";
    ctx.fillText(`This level — ${cur}: ${this.levelRewardCount}`, panelX + 10, panelY + 98);
    ctx.textAlign = "left";
  }

  drawTitle() {
    ctx.drawImage(this.assets.bg_title, 0, 0, WIDTH, HEIGHT);
    ctx.fillStyle = "rgba(10,5,30,0.55)";
    ctx.fillRect(0, 0, WIDTH, HEIGHT);
    ctx.textAlign = "center";
    ctx.fillStyle = "#ffe850";
    ctx.font = "bold 42px Consolas, monospace";
    ctx.fillText("GLITCH TRAINING PROGRAM", WIDTH / 2, 180);
    ctx.fillStyle = "#fff";
    ctx.font = "22px Consolas, monospace";
    ctx.fillText("JavaScript / HTML5 Edition", WIDTH / 2, 230);
    ctx.fillStyle = "#c8b8ff";
    ctx.font = "18px Consolas, monospace";
    ctx.fillText("Press any key to start", WIDTH / 2, 320);
    ctx.fillText("Space jump · A/D move · C crawl · Down fast-fall · R dash · S dodge · E tips", WIDTH / 2, 360);
    ctx.textAlign = "left";
  }

  drawOverlay(title, lines, hint) {
    ctx.fillStyle = "rgba(0,0,0,0.75)";
    ctx.fillRect(0, 0, WIDTH, HEIGHT);
    ctx.textAlign = "center";
    ctx.fillStyle = "#fff";
    ctx.font = "bold 36px Consolas, monospace";
    ctx.fillText(title, WIDTH / 2, 160);
    ctx.font = "18px Consolas, monospace";
    lines.forEach((line, i) => ctx.fillText(line, WIDTH / 2, 220 + i * 32));
    ctx.fillStyle = "#aab";
    ctx.fillText(hint, WIDTH / 2, HEIGHT - 60);
    ctx.textAlign = "left";
  }

  draw() {
    if (this.state === STATE.PLAYING || this.state === STATE.PAUSED) {
      this.drawPlaying();
      if (this.state === STATE.PAUSED) {
        this.drawOverlay("PAUSED", ["P or Esc to resume"], "Q to quit");
      }
    } else if (this.state === STATE.TITLE) {
      this.drawTitle();
    } else if (this.state === STATE.TRANSITION_L2) {
      this.drawOverlay(
        "LEVEL 1 COMPLETE",
        ["Circus survived.", "Next: Abandoned Park"],
        this.transitionTimer > 0 ? `Wait ${Math.ceil(this.transitionTimer)}s...` : "Press any key"
      );
    } else if (this.state === STATE.TRANSITION_L3) {
      this.drawOverlay(
        "LEVEL 2 COMPLETE",
        ["Park survived.", "Next: Chaotic Beach"],
        this.transitionTimer > 0 ? `Wait ${Math.ceil(this.transitionTimer)}s...` : "Press any key"
      );
    } else if (this.state === STATE.GAME_OVER) {
      this.drawOverlay("GAME OVER", [`Level: ${SCENE_NAMES[this.sceneIndex]}`, `Score: ${this.score}`], "Enter = title");
    } else if (this.state === STATE.GAME_WIN) {
      this.drawOverlay("YOU WIN!", [`Score: ${this.score}`, `HP: ${Math.floor(this.player.hp)}`], "Enter = title");
    }
  }

  update(dt) {
    if (this.state === STATE.PLAYING) this.updatePlaying(dt);
    else if (this.state === STATE.TRANSITION_L2 || this.state === STATE.TRANSITION_L3) {
      this.transitionTimer -= dt;
    }
  }
}

let game = null;
let last = performance.now();
let gameRunning = true;

function normalizeKey(e) {
  const k = e.key.toLowerCase();
  if (k === " ") return " ";
  return k;
}

window.addEventListener("keydown", (e) => {
  const k = normalizeKey(e);
  if (!keys.has(k)) keysPressed.add(k);
  keys.add(k);
  if (["arrowup", "arrowdown", "arrowleft", "arrowright", " "].includes(k)) e.preventDefault();

  if (!game) return;
  if (game.state === STATE.TITLE && keysPressed.size) {
    game.resetGame();
    game.state = STATE.PLAYING;
  } else if (game.state === STATE.PLAYING) {
    if (k === "p" || k === "escape") game.state = STATE.PAUSED;
    if (k === "q") game.state = STATE.TITLE;
  } else if (game.state === STATE.PAUSED) {
    if (k === "p" || k === "escape") game.state = STATE.PLAYING;
  } else if (game.state === STATE.TRANSITION_L2 && game.transitionTimer <= 0) {
    game.sceneIndex = 1;
    game.resetScene();
    game.state = STATE.PLAYING;
  } else if (game.state === STATE.TRANSITION_L3 && game.transitionTimer <= 0) {
    game.sceneIndex = 2;
    game.resetScene();
    game.state = STATE.PLAYING;
  } else if ((game.state === STATE.GAME_OVER || game.state === STATE.GAME_WIN) && k === "enter") {
    game.state = STATE.TITLE;
  }
});

window.addEventListener("keyup", (e) => {
  keys.delete(normalizeKey(e));
});

function loop(now) {
  const dt = Math.min(0.05, (now - last) / 1000);
  last = now;

  if (game && gameRunning) {
    game.update(dt);
    game.draw();
  }
  keysPressed.clear();
  requestAnimationFrame(loop);
}

async function main() {
  if (window.location.protocol === "file:") {
    document.getElementById("hint").textContent =
      "Open via http://localhost:8080 — run: python -m http.server 8080";
  }
  ctx.fillStyle = "#120820";
  ctx.fillRect(0, 0, WIDTH, HEIGHT);
  ctx.fillStyle = "#fff";
  ctx.font = "20px Consolas, monospace";
  ctx.fillText("Loading assets...", WIDTH / 2 - 80, HEIGHT / 2);
  try {
    const assets = await loadAssets();
    game = new Game(assets);
    game.state = STATE.TITLE;
    document.getElementById("hint").textContent =
      "Click canvas · Space = jump · Run: python run_game.py for desktop version";
  } catch (err) {
    ctx.fillStyle = "#f88";
    ctx.font = "16px Consolas, monospace";
    ctx.fillText("Load failed. Start a local server:", 40, HEIGHT / 2 - 20);
    ctx.fillText("  python -m http.server 8080", 40, HEIGHT / 2 + 10);
    ctx.fillText("Then open http://localhost:8080/", 40, HEIGHT / 2 + 40);
    ctx.fillText(String(err.message), 40, HEIGHT / 2 + 70);
    console.error(err);
  }
  requestAnimationFrame(loop);
}

main();
