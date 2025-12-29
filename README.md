# The Spinning Donut (ASCII Torus)

This project renders a 3D rotating donut (mathematically known as a *torus*) directly in your terminal using ASCII characters. It uses fundamental concepts of 3D computer graphics—rendering, lighting, and projection—built from scratch in Python.

## How to Run

1.  Open your terminal or command prompt.
2.  Navigate to the folder containing `doughnut.py`.
3.  Run the following command:

```bash
python3 doughnut.py
```

*Press `Ctrl+C` to stop the animation.*

---

## How It Works: A Step-by-Step Manual

Imagine you are sculpting a donut out of digital clay. Here is how the computer does it, step by step.

### Step 1: The Shape (Geometry)

A donut shape is called a **Torus**. To make one mathematically, we do this:
1.  Take a circle (like a hula hoop).
2.  Take a smaller circle (the cross-section of the tube).
3.  Sweep the small circle around the path of the big circle.

We use two angles to describe every point on the surface:
*   **Theta (v)**: The angle around the tube itself.
*   **Phi (u)**: The angle around the center of the donut hole.

```text
      /---\ 
     /     \  <-- The Tube (Cross-section)
    |   .   |
     \     /
      \---/ 
        |
        |
        |
       ( )  <-- Center of the Donut
```

### Step 2: Rotating in 3D

Once we have a point on the donut (X, Y, Z), we want it to spin. We use **Rotation Matrices**.
Think of a matrix as a machine that takes a point and moves it to a new location based on an angle.

*   **X-Rotation**: tumbles the donut forward/backward.
*   **Z-Rotation**: spins the donut like a wheel.

By combining these every frame, the donut tumbles in complex ways.

### Step 3: 3D to 2D (Perspective Projection)

Your screen is flat (2D), but the donut is 3D. We need to "squash" the 3D coordinates onto the screen.
We use a simple rule: **Things that are further away look smaller.**

*   We take the `x` and `y` coordinates.
*   We divide them by the `z` (depth).
*   If `z` is big (far away), `x` and `y` become small (shrink towards the center).

```text
    Eye O
         \
          \   Screen
           |     |
           |     * (projected point)
           |    /|
           |   / |
              /  |
             O   |
           Object
```

### Step 4: Lighting (Shading)

How do we make it look 3D? Shadows!
We pick a **Light Direction** (e.g., light coming from behind your shoulder).

For every point on the donut, we calculate the **Normal Vector**. This is an invisible arrow pointing straight out from the surface.
*   If the arrow points **at** the light, the surface is bright (`@`, `#`).
*   If the arrow points **sideways**, it's dim (`:`, `.`).
*   If it points **away**, it's dark (space).

```text
      Light
        |
        v
      \ | /
    ---\|/---
        
   Bright Spot!
```

### Step 5: The Z-Buffer (Hidden Surface Removal)

Since the donut is transparent (it's just points), we might see the back of the donut through the front. We don't want that!
We use a **Z-Buffer** (Depth Buffer).

1.  Imagine a grid the same size as your screen.
2.  Before drawing a character at a specific spot, we check: "Is this point closer to the camera than what I already drew here?"
3.  If **YES**: We draw the new character and remember its depth.
4.  If **NO**: We skip it (it's behind something else).

### Step 6: ASCII Rendering

Finally, we take the brightness value (from Step 4) and pick a character.
*   Brightest: `@`
*   Medium: `%`
*   Dim: `.`
*   Dark: (space)

When we print all these characters together, your brain connects the dots and sees a spinning 3D donut!
