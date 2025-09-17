import random
import pyglet
import numpy as np

class Ghost:
    def __init__(self, sprites, n, difficulty=3):
        self.sprites = sprites
        self.n = n
        self.difficulty = difficulty
        self.restore()

    def restore(self):
        self.x = 0
        self.y = 0
        self.current_direction = 0
        self.did_catch_pacman = False
        self.path = None
        self.current_target = None
        self.set_active_rules()

    def set_active_rules(self):
        """Встановлюємо активні правила залежно від рівня складності"""
        if self.difficulty == 1:
            self.active_rules = ['R1', 'R5']  # Легкий: локальна навігація + випадковий рух
        elif self.difficulty == 2:
            self.active_rules = ['R1', 'R2', 'R5']  # Середній: додаємо видимість Pacman
        else:
            self.active_rules = ['R1', 'R2', 'R3', 'R4', 'R5']  # Важкий: координація, уникнення інших привидів

    def move(self, game_map, ghosts, pacman):
        free_neighbours = game_map.get_free_neighbours_for_ghost(self.x, self.y)

        # Перевірка видимості Pacman
        pacman_visible = False
        if 'R2' in self.active_rules:
            pacman_visible = self.is_pacman_visible(game_map, pacman, radius=5)

        if pacman_visible:
            # рухаємося до Pacman по обмеженому BFS
            path = self.limited_bfs(game_map, (self.x, self.y), (pacman.x, pacman.y), depth=5)
            if path and len(path) > 1:
                self.current_target = path[-1]
                self.x, self.y = path[1]
        else:
            # Випадковий рух
            if free_neighbours:
                self.x, self.y = random.choice(free_neighbours)

        # Уникнення інших привидів
        if 'R3' in self.active_rules:
            other_positions = [(g.x, g.y) for g in ghosts if g != self]
            if (self.x, self.y) in other_positions:
                free_neighbours = [n for n in free_neighbours if n not in other_positions]
                if free_neighbours:
                    self.x, self.y = random.choice(free_neighbours)

        # Зміна напрямку для спрайта
        self.update_direction()

        # Перевірка на зловлення Pacman
        if abs(self.x - pacman.x) + abs(self.y - pacman.y) <= 1:
            self.caught_pacman()

    def limited_bfs(self, game_map, start, target, depth=5):
        """BFS з обмеженою глибиною"""
        queue = [(start, 0)]
        visited = set()
        parent = {}
        visited.add(start)

        while queue:
            (current, dist) = queue.pop(0)
            if current == target or dist >= depth:
                break
            for neighbour in game_map.get_free_neighbours_for_ghost(*current):
                if neighbour not in visited:
                    visited.add(neighbour)
                    parent[neighbour] = current
                    queue.append((neighbour, dist + 1))

        # Відновлення шляху
        path = []
        curr = target
        while curr in parent:
            path.append(curr)
            curr = parent[curr]
        if path:
            path.append(start)
            return path[::-1]
        return []

    def is_pacman_visible(self, game_map, pacman, radius=5):
        """Перевіряємо чи Pacman в межах видимості"""
        return abs(self.x - pacman.x) + abs(self.y - pacman.y) <= radius

    def update_direction(self):
        """Оновлює напрямок для спрайта"""
        if not hasattr(self, 'prev_x'):
            self.prev_x, self.prev_y = self.x, self.y
        dx = self.x - self.prev_x
        dy = self.y - self.prev_y
        if dx > 0:
            self.current_direction = 1
        elif dx < 0:
            self.current_direction = 3
        elif dy > 0:
            self.current_direction = 0
        elif dy < 0:
            self.current_direction = 2
        self.prev_x, self.prev_y = self.x, self.y

    def on_draw(self, tile_size):
        current_sprite = self.sprites[self.current_direction]
        current_sprite.x = self.x * tile_size
        current_sprite.y = self.y * tile_size
        number = pyglet.text.Label(str(self.n), font_name='Times New Roman', font_size=12,
                                   x=self.x * tile_size, y=self.y * tile_size)
        current_sprite.draw()
        number.draw()

    def caught_pacman(self):
        self.did_catch_pacman = True
        print(f"GHOST {self.n} CAUGHT PACMAN")