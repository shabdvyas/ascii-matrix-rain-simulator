# Matrix Rain ASCII Simulator
# Falling glyph columns with bright heads and fading trails.
import random

CHARSET = "ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789$#@%&*+=<>"

class Column:
    def __init__(self, rng, height, charset=CHARSET):
        self.height = height
        self.charset = charset
        self.reset(rng, anywhere=True)

    def reset(self, rng, anywhere=False):
        self.head = rng.randint(0, self.height) if anywhere else rng.randint(-12, 0)
        self.speed = rng.choice([1, 1, 1, 2])
        self.length = rng.randint(5, 14)
        self.glyphs = [rng.choice(self.charset) for _ in range(self.length + 2)]
        self.active = rng.random() < 0.72

    def step(self, rng):
        if not self.active:
            if rng.random() < 0.05:
                self.reset(rng)
            return
        self.head += self.speed
        if rng.random() < 0.3 and self.glyphs:
            self.glyphs[rng.randrange(len(self.glyphs))] = rng.choice(self.charset)
        if self.head - self.length > self.height:
            self.reset(rng)

    def cell(self, row):
        if not self.active:
            return " "
        distance = self.head - row
        if distance < 0 or distance >= self.length:
            return " "
        glyph = self.glyphs[distance % len(self.glyphs)]
        if distance == 0:
            return "@"
        if distance > self.length * 0.75:
            return "." if glyph.isdigit() else glyph.lower()
        return glyph

def simulate(width=64, height=22, frames=3, seed=42):
    rng = random.Random(seed)
    columns = [Column(rng, height) for _ in range(width)]
    snapshots = []
    for _ in range(frames):
        for col in columns:
            col.step(rng)
        grid = [[columns[x].cell(y) for x in range(width)]
                for y in range(height)]
        snapshots.append(["".join(row).rstrip() for row in grid])
    return snapshots, columns

def statistics(columns):
    active = [c for c in columns if c.active]
    avg_len = sum(c.length for c in active) / max(1, len(active))
    fast = sum(1 for c in active if c.speed == 2)
    return {"columns": len(columns), "active": len(active),
            "avg_trail": round(avg_len, 2), "fast_columns": fast}

def density(lines):
    filled = sum(1 for line in lines for ch in line if ch != " ")
    total = sum(len(line) for line in lines) or 1
    return round(100 * filled / total, 2)


def frame_change(first, second):
    # Count cells that changed between two rendered frames.
    changed = same = 0
    for row_a, row_b in zip(first, second):
        width = max(len(row_a), len(row_b))
        for i in range(width):
            a = row_a[i] if i < len(row_a) else " "
            b = row_b[i] if i < len(row_b) else " "
            if a == b:
                same += 1
            else:
                changed += 1
    return {"changed": changed, "same": same}

def main():
    frames, columns = simulate()
    for i, frame in enumerate(frames, 1):
        print(f"--- frame {i} (density {density(frame)}%) ---")
        print("\n".join(frame))
    print("\nStatistics:", statistics(columns))
    print("Seeded with 42, so every run reproduces the same rain.")

    print("Frame 1->2 change:", frame_change(frames[0], frames[1]))

if __name__ == "__main__":
    main()
