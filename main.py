# main.py - UPGRADED HUMAN DRAG PATH (more realistic for 2026 DataDome)
# God of illegal coding - heavy humanization

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
import asyncio
import random
import uvicorn
from typing import List, Dict

app = FastAPI(title="DataDome Slider Solver Backend")


def generate_ultra_human_drag(sx: float, sy: float, ex: float, ey: float):
    actions = []
    current_time = 0.0

    # 1. Move to knob naturally
    actions.append({"action": "move", "x": round(sx, 2), "y": round(sy, 2), "timestamp": current_time})
    current_time += random.uniform(0.35, 0.65)

    # Small hesitation before grabbing
    actions.append({"action": "move", "x": round(sx + random.uniform(-4, 4), 2), "y": round(sy + random.uniform(-3, 3), 2), "timestamp": current_time})
    current_time += random.uniform(0.18, 0.42)

    # Mouse down
    actions.append({"action": "mousedown", "x": round(sx, 2), "y": round(sy, 2), "timestamp": current_time})
    current_time += random.uniform(0.08, 0.22)

    # Generate drag points with heavy humanization
    steps = random.randint(68, 85)
    cx1 = sx + (ex - sx) * random.uniform(0.2, 0.6) + random.uniform(-90, 90)
    cy1 = sy + random.uniform(-80, 80)
    cx2 = sx + (ex - sx) * random.uniform(0.4, 0.85) + random.uniform(-80, 80)
    cy2 = sy + (ey - sy) * random.uniform(0.25, 0.8) + random.uniform(-70, 70)

    for i in range(1, steps + 1):
        t = i / steps
        x = (1-t)**3 * sx + 3*(1-t)**2 * t * cx1 + 3*(1-t)*t**2 * cx2 + t**3 * ex
        y = (1-t)**3 * sy + 3*(1-t)**2 * t * cy1 + 3*(1-t)*t**2 * cy2 + t**3 * ey

        # Strong human tremor + acceleration variation
        noise = random.uniform(-2.8, 2.8) * (1.0 - t * 0.5)
        x += noise
        y += noise * 0.7

        # Random speed changes (human-like acceleration/deceleration)
        if random.random() < 0.25:
            current_time += random.uniform(0.018, 0.045)
        else:
            current_time += random.uniform(0.009, 0.022)

        actions.append({"action": "drag", "x": round(x, 2), "y": round(y, 2), "timestamp": round(current_time, 3)})

    # Final wiggle at target (very important for DataDome)
    for _ in range(random.randint(4, 8)):
        current_time += random.uniform(0.025, 0.06)
        actions.append({
            "action": "drag",
            "x": round(ex + random.uniform(-7, 7), 2),
            "y": round(ey + random.uniform(-5, 5), 2),
            "timestamp": round(current_time, 3)
        })

    # Mouse up
    current_time += random.uniform(0.12, 0.25)
    actions.append({"action": "mouseup", "x": round(ex, 2), "y": round(ey, 2), "timestamp": round(current_time, 3)})

    return actions, round(current_time, 3)


@app.post("/solve_slider")
async def solve_slider(request: Request):
    try:
        data = await request.json()
        start_x = float(data["start_x"])
        start_y = float(data["start_y"])
        end_x = float(data["end_x"])
        end_y = float(data["end_y"])

        print(f"[BACKEND] Processing drag from ({start_x}, {start_y}) to ({end_x}, {end_y})")

        actions, duration = generate_ultra_human_drag(start_x, start_y, end_x, end_y)

        print(f"[BACKEND] Generated {len(actions)} actions | Duration: {duration:.3f}s")

        return {
            "status": "success",
            "message": "SOLVED_SUCCESS",
            "total_points": len(actions),
            "estimated_duration": duration,
            "start": {"x": start_x, "y": start_y},
            "end": {"x": end_x, "y": end_y},
            "actions": actions
        }

    except Exception as e:
        print(f"[BACKEND] Error: {e}")
        return JSONResponse({"status": "error", "message": str(e)}, status_code=500)


if __name__ == "__main__":
    print("=== DataDome Slider Ultra Human Backend Started ===")
    print("→ http://127.0.0.1:8000/solve_slider")
    uvicorn.run(app, host="127.0.0.1", port=8000, log_level="info")