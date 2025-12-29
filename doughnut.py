import math
import time
import os

# Screen dimension
SCREEN_WIDTH = 80
SCREEN_HEIGHT = 40  # Reduced height for better aspect ratio in terminal

# Torus parameters
TORUS_RADIUS_MAJOR = 2  # R
TORUS_RADIUS_MINOR = 1  # r

# Light direction (normalized)
LIGHT_DIRECTION = [0, 1, -1]
# Normalize light vector
ld_len = math.sqrt(sum(x*x for x in LIGHT_DIRECTION))
LIGHT_DIRECTION = [x/ld_len for x in LIGHT_DIRECTION]

def get_torus_point(u, v, R, r):
    """Get 3D coordinates of a point on torus and its normal vector"""
    # Torus point
    x = (R + r * math.cos(v)) * math.cos(u)
    y = (R + r * math.cos(v)) * math.sin(u)
    z = r * math.sin(v)
    
    # Normal vector (points away from the tube center)
    nx = math.cos(v) * math.cos(u)
    ny = math.cos(v) * math.sin(u)
    nz = math.sin(v)
    
    return [x, y, z], [nx, ny, nz]

# Rotation matrices
def rotation_matrix_x(angle):
    """Create rotation matrix around X axis"""
    return [
        [1, 0, 0],
        [0, math.cos(angle), -math.sin(angle)],
        [0, math.sin(angle), math.cos(angle)]
    ]
    
def rotation_matrix_y(angle):
    """Create rotation matrix around Y axis"""
    return [
        [math.cos(angle), 0, math.sin(angle)],
        [0, 1, 0],
        [-math.sin(angle), 0, math.cos(angle)]
    ]

def rotation_matrix_z(angle):
    """Create rotation matrix around Z axis"""
    return [
        [math.cos(angle), -math.sin(angle), 0],
        [math.sin(angle), math.cos(angle), 0],
        [0, 0, 1]
    ]

# Matrix multiplication
def multiply_matrix_vector(matrix, vector):
    """Multiply a 3x3 matrix with a 3D vector"""
    result = [0, 0, 0]
    for i in range(3):
        result[i] = sum(matrix[i][j] * vector[j] for j in range(3))
    return result

# Convert 3D to 2D
def project_3d_to_2d(x, y, z, screen_width, screen_height):
    """Project 3D to 2D screen with perspective"""
    # Perspective: further objects appear smaller
    # Camera distance constant (K2 in some literature)
    distance = 5 
    # Inverse depth (1/z) - used for z-buffer and projection scaling
    # We add 'distance' to z to move the object in front of the camera
    # (assuming camera is at z=0 and object is at z=distance)
    ooz = 1 / (z + distance) 
    
    # Project to screen coordinates
    # K1 is a scaling factor based on screen size (often screen_width * K2 * 3 / (8 * (R+r)))
    K1 = screen_width * distance * 3 / (8 * (TORUS_RADIUS_MAJOR + TORUS_RADIUS_MINOR))
    
    screen_x = int(screen_width / 2 + K1 * ooz * x)
    # y is inverted in terminal usually, but here we just map it. 
    # Multiply by 0.5 because terminal characters are rectangular (taller than wide)
    screen_y = int(screen_height / 2 - K1 * ooz * y * 0.5) 
    
    return screen_x, screen_y, ooz

def calculate_brightness(normal, light_direction):
    """Calculate brightness based on angle between normal and light"""
    dot_product = sum(n * l for n, l in zip(normal, light_direction))
    return max(0, dot_product)

def get_ascii_char(brightness):
    """Convert brightness to ASCII character"""
    chars = ".,-~:;=!*#$@"
    index = int(brightness * (len(chars) - 1))
    return chars[max(0, min(len(chars)-1, index))]

def main():
    angle_x, angle_y, angle_z = 0, 0, 0
    
    # Step sizes for u (phi) and v (theta)
    # Smaller steps = denser donut, more CPU
    step_u = 0.07 # Around the big circle
    step_v = 0.02 # Around the tube
    
    while True:
        # Create fresh buffers
        # Frame buffer stores characters
        frame_buffer = [[' ' for _ in range(SCREEN_WIDTH)] for _ in range(SCREEN_HEIGHT)]
        # Z-buffer stores inverse depth (larger = closer)
        z_buffer = [[0 for _ in range(SCREEN_WIDTH)] for _ in range(SCREEN_HEIGHT)]
        
        # Precompute rotation matrices for this frame
        Rx = rotation_matrix_x(angle_x)
        Rz = rotation_matrix_z(angle_z)
        
        # Combine rotations (Rotate X then Z is standard for a tumbling look)
        # We manually multiply vector by Rx then Rz
        
        # 1. Loop through u (0 to 2pi) - angle around the torus center
        u = 0
        while u < 2 * math.pi:
            # 2. Loop through v (0 to 2pi) - angle around the tube
            v = 0
            while v < 2 * math.pi:
                
                # Get point and normal
                point, normal = get_torus_point(u, v, TORUS_RADIUS_MAJOR, TORUS_RADIUS_MINOR)
                
                # Apply Rotations
                # Rotate point
                rotated_point = multiply_matrix_vector(Rx, point)
                rotated_point = multiply_matrix_vector(Rz, rotated_point)
                
                # Rotate normal
                rotated_normal = multiply_matrix_vector(Rx, normal)
                rotated_normal = multiply_matrix_vector(Rz, rotated_normal)
                
                # Project to 2D
                x, y, z = rotated_point
                sx, sy, ooz = project_3d_to_2d(x, y, z, SCREEN_WIDTH, SCREEN_HEIGHT)
                
                # Check bounds
                if 0 <= sx < SCREEN_WIDTH and 0 <= sy < SCREEN_HEIGHT:
                    # Z-buffer check
                    # ooz (one over z) is larger if point is closer
                    if ooz > z_buffer[sy][sx]:
                        z_buffer[sy][sx] = ooz
                        
                        # Calculate lighting
                        luminance = calculate_brightness(rotated_normal, LIGHT_DIRECTION)
                        frame_buffer[sy][sx] = get_ascii_char(luminance)
                
                v += step_v
            u += step_u
            
        # Display the frame
        # Move cursor to top-left (ANSI escape code) to avoid flickering clear
        print("\033[H", end="") 
        for row in frame_buffer:
            print(''.join(row))
            
        # Update rotation angles
        angle_x += 0.05
        angle_z += 0.03
    
        # time.sleep(0.01) # Adjust speed if necessary

if __name__ == "__main__":
    try:
        # Clear screen once initially
        os.system('cls' if os.name == 'nt' else 'clear')
        main()
    except KeyboardInterrupt:
        print("\nExiting...")
