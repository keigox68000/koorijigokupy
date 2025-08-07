import pyxel
import random
import math

# Screen dimensions
SCREEN_WIDTH = 400
SCREEN_HEIGHT = 300
FPS = 60

# Cube constants
CUBE_SIZE = 22.5  # Scaled down from 45


class Player:
    """Represents the player's ship."""

    def __init__(self):
        self.x = 50
        self.y = 150
        self.width = 22.5  # Scaled down from 45
        self.height = 15  # Scaled down from 30
        self.base_speed = 150  # Scaled down from 300
        self.speed_level = 1
        self.speed = self.base_speed
        self.visible = True

    def update(self):
        """Updates the player's position based on input."""
        if not self.visible:
            return
        # The speed is pixels per frame, not per second
        if pyxel.btn(pyxel.KEY_UP) and self.y > self.height / 2:
            self.y -= self.speed / FPS
        if pyxel.btn(pyxel.KEY_DOWN) and self.y < SCREEN_HEIGHT - self.height / 2:
            self.y += self.speed / FPS
        if pyxel.btn(pyxel.KEY_LEFT) and self.x > 0:
            self.x -= self.speed / FPS
        if pyxel.btn(pyxel.KEY_RIGHT) and self.x < SCREEN_WIDTH - self.width:
            self.x += self.speed / FPS

    def draw(self):
        """Draws the player ship."""
        if not self.visible:
            return
        # pyxel.tri(x1, y1, x2, y2, x3, y3, col)
        pyxel.tri(
            self.x,
            self.y - self.height / 2,
            self.x + self.width,
            self.y,
            self.x,
            self.y + self.height / 2,
            pyxel.COLOR_WHITE,
        )

    def change_speed(self):
        """Cycles through speed levels."""
        self.speed_level += 1
        if self.speed_level > 4:
            self.speed_level = 1
        multipliers = [1.0, 1.5, 2.0, 2.5]
        self.speed = self.base_speed * multipliers[self.speed_level - 1]


class Cube:
    """Represents the ice cube enemies."""

    def __init__(self, is_title_cube=False):
        self.is_title_cube = is_title_cube
        self.size = CUBE_SIZE
        self.x = SCREEN_WIDTH
        self.y = random.uniform(0, SCREEN_HEIGHT - self.size)

        # Adjusted speed for Pyxel's frame-based updates
        initial_speed = (random.uniform(60, 90)) * (
            0.8 if is_title_cube else App.cube_speed_multiplier
        )
        self.vx = -initial_speed / FPS
        self.vy = 0

        self.angle = 0
        self.rotation_speed = (random.random() - 0.5) * 4
        self.state = "moving"
        self.color = pyxel.COLOR_CYAN
        self.has_attacked = False
        self.has_rear_attacked = False

    def update(self, player):
        """Updates the cube's position and behavior."""
        if self.state == "moving":
            # Forward attack logic
            if (
                not self.is_title_cube
                and not self.has_attacked
                and self.vx < 0
                and self.x < SCREEN_WIDTH * 0.9
            ):
                if random.random() < 0.01:
                    self.has_attacked = True
                    current_speed = math.sqrt(self.vx**2 + self.vy**2)
                    new_speed = current_speed * 3.0
                    angle_to_player = math.atan2(player.y - self.y, player.x - self.x)
                    self.vx = math.cos(angle_to_player) * new_speed
                    self.vy = math.sin(angle_to_player) * new_speed

            # Rear attack logic
            if (
                not self.is_title_cube
                and not self.has_rear_attacked
                and self.vx < 0
                and self.x < player.x - self.size
            ):
                if random.random() < 0.015:
                    self.has_rear_attacked = True
                    current_speed = math.sqrt(self.vx**2 + self.vy**2)
                    reverse_speed = current_speed * 1.5
                    angle_to_player = math.atan2(player.y - self.y, player.x - self.x)
                    self.vx = math.cos(angle_to_player) * reverse_speed
                    self.vy = math.sin(angle_to_player) * reverse_speed

            self.x += self.vx
            self.y += self.vy
            self.angle += self.rotation_speed * (1 / FPS)

    def draw(self):
        """Draws the rotating cube."""
        half_size = self.size / 2
        center_x = self.x + half_size
        center_y = self.y + half_size

        # Calculate rotated corners
        corners = []
        for i in range(4):
            angle = self.angle + math.pi / 4 + (math.pi / 2 * i)
            x = center_x + half_size * math.cos(angle)
            y = center_y + half_size * math.sin(angle)
            corners.append((x, y))

        # Pyxel doesn't have a direct rotated rect, so we draw lines
        for i in range(4):
            start_point = corners[i]
            end_point = corners[(i + 1) % 4]
            pyxel.line(
                start_point[0], start_point[1], end_point[0], end_point[1], self.color
            )

    def stop(self, particles_list):
        """Stops the cube and creates an explosion."""
        self.state = "stopped"
        self.color = pyxel.COLOR_DARK_BLUE
        particle_x = max(0, self.x)
        create_explosion(
            particles_list,
            particle_x,
            self.y + self.size / 2,
            30,
            [pyxel.COLOR_WHITE, pyxel.COLOR_LIGHT_BLUE, pyxel.COLOR_CYAN],
        )


class Particle:
    """Represents a single particle for explosions."""

    def __init__(self, x, y, color, max_speed=5):
        self.x = x
        self.y = y
        angle = random.uniform(0, 2 * math.pi)
        speed = random.uniform(0, max_speed / 2.0)  # Adjusted speed
        self.vx = math.cos(angle) * speed
        self.vy = math.sin(angle) * speed
        self.size = random.uniform(1, 3)
        self.color = color
        self.lifespan = random.randint(40, 100)

    def update(self):
        """Updates the particle's state."""
        self.lifespan -= 1
        self.x += self.vx
        self.y += self.vy
        self.vx *= 0.96
        self.vy *= 0.96

    def draw(self):
        """Draws the particle."""
        # Use pyxel.pset for small particles
        if self.lifespan > 0:
            # Fade out effect
            if self.lifespan < 20:
                # This is a trick to simulate alpha blending. It won't be perfect.
                # We'll just stop drawing it to avoid complexity.
                pass
            else:
                pyxel.pset(self.x, self.y, self.color)


def create_explosion(particles_list, x, y, count, colors, max_speed=5):
    """Generates a burst of particles."""
    for _ in range(count):
        color = random.choice(colors)
        particles_list.append(Particle(x, y, color, max_speed))


class App:
    """The main application class for the Pyxel game."""

    # Class variables to be accessed by Cube instances
    cube_speed_multiplier = 1.0

    def __init__(self):
        pyxel.init(SCREEN_WIDTH, SCREEN_HEIGHT, title="Nouryou! Kouri Jigoku", fps=FPS)

        # Game state and variables
        self.game_state = "title"
        self.player = Player()
        self.cubes = []
        self.particles = []
        self.title_cubes = []

        self.score = 0
        self.stage = 1
        self.cubes_spawned_this_stage = 0

        # Timers (frame-based)
        self.cube_spawn_timer = 0
        self.cube_spawn_interval = 20
        self.blink_timer = 0
        self.game_over_timer = 0
        self.exploding_timer = 0

        pyxel.run(self.update, self.draw)

    def reset_game(self):
        """Resets the game to its initial state."""
        self.game_state = "playing"
        self.player = Player()
        self.player.visible = True

        self.score = 0
        self.stage = 1
        self.cubes_spawned_this_stage = 0
        App.cube_speed_multiplier = 1.0
        self.cube_spawn_interval = 20

        self.cubes.clear()
        self.particles.clear()

    def next_stage(self):
        """Transitions to the next stage."""
        self.stage += 1
        self.cubes_spawned_this_stage = 0
        App.cube_speed_multiplier *= 1.10

        rainbow_colors = [
            pyxel.COLOR_RED,
            pyxel.COLOR_ORANGE,
            pyxel.COLOR_YELLOW,
            pyxel.COLOR_LIME,
            pyxel.COLOR_DARK_BLUE,
            pyxel.COLOR_PURPLE,
        ]
        for cube in self.cubes:
            create_explosion(
                self.particles,
                cube.x + cube.size / 2,
                cube.y + cube.size / 2,
                50,
                rainbow_colors,
                max_speed=7,
            )
        self.cubes.clear()

    def get_required_cubes_for_stage(self):
        """Calculates the number of cubes needed for the current stage."""
        return 20 + (self.stage - 1) * 10

    def check_player_collision(self):
        """Checks for collision between the player and any cube."""
        if not self.player.visible:
            return False
        # Simplified player hitbox (a rectangle)
        player_box = (
            self.player.x,
            self.player.y - self.player.height / 2,
            self.player.width,
            self.player.height,
        )
        for cube in self.cubes:
            cube_box = (cube.x, cube.y, cube.size, cube.size)
            if (
                player_box[0] < cube_box[0] + cube_box[2]
                and player_box[0] + player_box[2] > cube_box[0]
                and player_box[1] < cube_box[1] + cube_box[3]
                and player_box[1] + player_box[3] > cube_box[1]
            ):
                return True
        return False

    def check_cube_collisions(self, moving_cube):
        """Checks for collisions between a moving cube and stopped obstacles."""
        # Wall collision
        if moving_cube.x <= 0:
            moving_cube.x = 0
            return True
        if moving_cube.y <= 0:
            moving_cube.y = 0
            return True
        if moving_cube.y + moving_cube.size >= SCREEN_HEIGHT:
            moving_cube.y = SCREEN_HEIGHT - moving_cube.size
            return True

        # Collision with other stopped cubes
        for stopped_cube in self.cubes:
            if moving_cube is not stopped_cube and stopped_cube.state == "stopped":
                if (
                    moving_cube.x < stopped_cube.x + stopped_cube.size
                    and moving_cube.x + moving_cube.size > stopped_cube.x
                    and moving_cube.y < stopped_cube.y + stopped_cube.size
                    and moving_cube.y + moving_cube.size > stopped_cube.y
                ):
                    # A simple push-back logic
                    moving_cube.x = stopped_cube.x + stopped_cube.size
                    return True
        return False

    def update(self):
        """Main update loop."""
        # --- Global Input Handling ---
        if pyxel.btnp(pyxel.KEY_Q):
            pyxel.quit()

        if self.game_state == "title":
            # Spawn title screen cubes
            self.cube_spawn_timer += 1
            if self.cube_spawn_timer > 6:  # Slower spawn for title
                self.title_cubes.append(Cube(is_title_cube=True))
                self.cube_spawn_timer = 0

            # Update title cubes
            for cube in self.title_cubes:
                cube.update(None)
            self.title_cubes = [c for c in self.title_cubes if c.x + c.size > 0]

            # Blink timer
            self.blink_timer = (self.blink_timer + 1) % 40  # approx 0.66s at 60fps

            # Start game on any key press or mouse click
            # The previous check was flawed because pyxel.KEY_UNKNOWN is 0.
            # We now check all keys up to a reasonable limit and the mouse button.
            start_key_pressed = any(pyxel.btnp(i) for i in range(280))
            if start_key_pressed or pyxel.btnp(pyxel.MOUSE_BUTTON_LEFT):
                self.reset_game()

        elif self.game_state == "playing":
            self.score += (10 * self.stage) * (1 / FPS)
            self.player.update()

            if pyxel.btnp(pyxel.KEY_LCTRL) or pyxel.btnp(pyxel.KEY_RCTRL):
                self.player.change_speed()

            # Cube spawning logic
            self.cube_spawn_timer += 1
            if self.cube_spawn_timer > self.cube_spawn_interval:
                self.cubes.append(Cube())
                self.cubes_spawned_this_stage += 1
                self.cube_spawn_timer = 0
                if self.cube_spawn_interval > 5:  # min interval
                    self.cube_spawn_interval -= 0.25

                if self.cubes_spawned_this_stage >= self.get_required_cubes_for_stage():
                    self.next_stage()

            # Update cubes
            for i in range(len(self.cubes) - 1, -1, -1):
                cube = self.cubes[i]
                if cube.state == "moving":
                    cube.update(self.player)
                    if (cube.vx > 0 and cube.x > SCREEN_WIDTH) or (
                        cube.x < -cube.size * 2
                    ):  # Remove if off-screen
                        self.cubes.pop(i)
                        continue
                    if self.check_cube_collisions(cube):
                        cube.stop(self.particles)

            # Check for player collision
            if self.check_player_collision():
                self.game_state = "exploding"
                self.exploding_timer = 120  # 2 seconds
                self.player.visible = False
                rainbow_colors = [
                    pyxel.COLOR_RED,
                    pyxel.COLOR_ORANGE,
                    pyxel.COLOR_YELLOW,
                    pyxel.COLOR_LIME,
                    pyxel.COLOR_DARK_BLUE,
                    pyxel.COLOR_PURPLE,
                ]
                create_explosion(
                    self.particles,
                    self.player.x + self.player.width / 2,
                    self.player.y,
                    150,
                    rainbow_colors,
                    max_speed=10,
                )

        elif self.game_state == "exploding":
            self.exploding_timer -= 1
            if self.exploding_timer <= 0:
                self.game_state = "gameOver"
                self.game_over_timer = 180  # 3 seconds

        elif self.game_state == "gameOver":
            self.game_over_timer -= 1
            if self.game_over_timer <= 0:
                self.game_state = "title"
                self.title_cubes.clear()  # Clear for a fresh title screen

        # Update particles regardless of game state
        for p in self.particles:
            p.update()
        self.particles = [p for p in self.particles if p.lifespan > 0]

    def draw(self):
        """Main draw loop."""
        pyxel.cls(1)  # Dark blue background

        # Draw game objects
        if self.game_state == "title":
            for cube in self.title_cubes:
                cube.draw()
        else:
            self.player.draw()
            for cube in self.cubes:
                cube.draw()
            for p in self.particles:
                p.draw()

        # --- Draw UI ---
        score_text = f"SCORE: {int(self.score)}"
        speed_text = f"SPEED: {self.player.speed_level}"
        stage_text = f"STAGE: {self.stage}"
        cubes_text = f"CUBES: {self.cubes_spawned_this_stage} / {self.get_required_cubes_for_stage()}"

        pyxel.text(5, 5, score_text, pyxel.COLOR_WHITE)
        pyxel.text(5, 15, speed_text, pyxel.COLOR_WHITE)
        pyxel.text(
            SCREEN_WIDTH - len(stage_text) * pyxel.FONT_WIDTH - 5,
            5,
            stage_text,
            pyxel.COLOR_WHITE,
        )
        pyxel.text(
            SCREEN_WIDTH - len(cubes_text) * pyxel.FONT_WIDTH - 5,
            15,
            cubes_text,
            pyxel.COLOR_WHITE,
        )

        # --- Draw Game State Text ---
        if self.game_state == "title":
            title_text = "Nouryou! Kouri Jigoku"  # Cool Down! Ice Hell
            start_text = "HIT ANY KEY OR CLICK"

            # Simple shadow effect
            pyxel.text(
                SCREEN_WIDTH / 2 - len(title_text) * pyxel.FONT_WIDTH / 2 + 1,
                SCREEN_HEIGHT / 2 - 20 + 1,
                title_text,
                pyxel.COLOR_BLACK,
            )
            pyxel.text(
                SCREEN_WIDTH / 2 - len(title_text) * pyxel.FONT_WIDTH / 2,
                SCREEN_HEIGHT / 2 - 20,
                title_text,
                pyxel.COLOR_CYAN,
            )

            if self.blink_timer < 20:
                pyxel.text(
                    SCREEN_WIDTH / 2 - len(start_text) * pyxel.FONT_WIDTH / 2,
                    SCREEN_HEIGHT / 2 + 10,
                    start_text,
                    pyxel.COLOR_WHITE,
                )

        elif self.game_state == "gameOver":
            over_text = "GAME OVER"
            final_score_text = f"FINAL SCORE: {int(self.score)}"
            pyxel.text(
                SCREEN_WIDTH / 2 - len(over_text) * pyxel.FONT_WIDTH / 2,
                SCREEN_HEIGHT / 2 - 10,
                over_text,
                pyxel.COLOR_RED,
            )
            pyxel.text(
                SCREEN_WIDTH / 2 - len(final_score_text) * pyxel.FONT_WIDTH / 2,
                SCREEN_HEIGHT / 2 + 10,
                final_score_text,
                pyxel.COLOR_WHITE,
            )


if __name__ == "__main__":
    App()
