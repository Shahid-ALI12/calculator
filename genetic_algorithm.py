"""
Genetic Algorithm Toolkit - Pure Python Implementation
Solves optimization problems using nature-inspired evolution:
  - String matching (evolve a target string)
  - Traveling Salesman Problem (TSP)
  - Function optimization (find global minimum/maximum)
  - Knapsack problem

No external dependencies. Uses only random, math, copy.
"""

import random
import math
import copy


# ─── CORE GENETIC ALGORITHM ENGINE ────────────────────────────────────────────

class Individual:
    """Represents a single candidate solution."""

    def __init__(self, genes, fitness=None):
        self.genes = genes
        self.fitness = fitness

    def __repr__(self):
        return f"Individual(fitness={self.fitness:.4f}, genes={self.genes[:5]}{'...' if len(self.genes) > 5 else ''})"


class GeneticAlgorithm:
    """Core genetic algorithm engine with configurable operators."""

    def __init__(self, pop_size=100, mutation_rate=0.01, crossover_rate=0.85,
                 elitism_count=2, tournament_size=5):
        self.pop_size = pop_size
        self.mutation_rate = mutation_rate
        self.crossover_rate = crossover_rate
        self.elitism_count = elitism_count
        self.tournament_size = tournament_size
        self.generation = 0
        self.history = []
        self.population = []
        self.best_individual = None

    def _tournament_select(self, population):
        """Select one individual via tournament selection."""
        contestants = random.sample(population, min(self.tournament_size, len(population)))
        return max(contestants, key=lambda ind: ind.fitness if ind.fitness is not None else 0)

    def _create_offspring(self, parent1, parent2):
        """Override in subclass or set via crossover_func."""
        if hasattr(self, 'crossover_func'):
            return self.crossover_func(parent1, parent2)
        return parent1, parent2

    def _mutate(self, individual):
        """Override in subclass or set via mutate_func."""
        if hasattr(self, 'mutate_func'):
            self.mutate_func(individual)

    def run(self, generations=100, verbose=True):
        """Run the genetic algorithm for given number of generations.

        Args:
            generations: Max number of generations
            verbose: Print progress

        Returns:
            Best individual found
        """
        for gen in range(1, generations + 1):
            self.generation = gen

            # Evaluate fitness
            for ind in self.population:
                if ind.fitness is None and hasattr(self, 'fitness_func'):
                    ind.fitness = self.fitness_func(ind.genes)

            # Sort by fitness (descending)
            self.population.sort(key=lambda x: x.fitness if x.fitness is not None else 0, reverse=True)

            # Track best
            self.best_individual = self.population[0]
            avg_fitness = sum(ind.fitness for ind in self.population) / len(self.population)
            self.history.append({
                "generation": gen,
                "best_fitness": self.best_individual.fitness,
                "avg_fitness": avg_fitness,
            })

            if verbose and gen % max(1, generations // 10) == 0:
                bar_len = 30
                progress = min(bar_len, int(bar_len * gen / generations))
                bar = "#" * progress + "." * (bar_len - progress)
                print(f"  Gen {gen:>5}/{generations} [{bar}] Best: {self.best_individual.fitness:.4f} | Avg: {avg_fitness:.4f}")

            # Early termination check
            if hasattr(self, 'termination_func') and self.termination_func(self.best_individual):
                print(f"  Terminated early at generation {gen}!")
                break

            # Create next generation
            new_pop = []

            # Elitism - carry over top individuals
            for i in range(min(self.elitism_count, len(self.population))):
                elite = Individual(copy.deepcopy(self.population[i].genes), self.population[i].fitness)
                new_pop.append(elite)

            # Fill rest via crossover + mutation
            while len(new_pop) < self.pop_size:
                if random.random() < self.crossover_rate:
                    p1 = self._tournament_select(self.population)
                    p2 = self._tournament_select(self.population)
                    c1_genes, c2_genes = self._create_offspring(p1, p2)
                    child1 = Individual(c1_genes)
                    child2 = Individual(c2_genes)
                    self._mutate(child1)
                    self._mutate(child2)
                    new_pop.extend([child1, child2])
                else:
                    parent = self._tournament_select(self.population)
                    child = Individual(copy.deepcopy(parent.genes))
                    self._mutate(child)
                    new_pop.append(child)

            self.population = new_pop[:self.pop_size]

        # Final evaluation
        for ind in self.population:
            if ind.fitness is None and hasattr(self, 'fitness_func'):
                ind.fitness = self.fitness_func(ind.genes)
        self.population.sort(key=lambda x: x.fitness if x.fitness is not None else 0, reverse=True)
        self.best_individual = self.population[0]
        return self.best_individual


def fitness_progress_ascii(history, width=50, height=12):
    """Render fitness progress as an ASCII line chart.

    Args:
        history: List of dicts with 'best_fitness' and 'avg_fitness'
        width, height: Chart dimensions

    Returns:
        List of strings forming the chart
    """
    if not history:
        return ["  No data to display."]

    best_vals = [h["best_fitness"] for h in history]
    avg_vals = [h["avg_fitness"] for h in history]

    all_vals = best_vals + avg_vals
    min_val = min(all_vals)
    max_val = max(all_vals)
    val_range = max_val - min_val if max_val != min_val else 1.0

    # Sample to fit width
    n = len(history)
    step = max(1, n // width)
    best_sampled = best_vals[::step][:width]
    avg_sampled = avg_vals[::step][:width]

    canvas = [[" " for _ in range(len(best_sampled) + 8)] for _ in range(height)]

    for i in range(len(best_sampled)):
        # Best fitness
        y_best = int((1 - (best_sampled[i] - min_val) / val_range) * (height - 1))
        y_best = max(0, min(height - 1, y_best))
        canvas[y_best][i + 6] = "#"

        # Average fitness
        y_avg = int((1 - (avg_sampled[i] - min_val) / val_range) * (height - 1))
        y_avg = max(0, min(height - 1, y_avg))
        canvas[y_avg][i + 6] = "."

    # Y-axis labels
    for row in range(height):
        val = max_val - (row / (height - 1)) * val_range if height > 1 else max_val
        label = f"{val:>7.3f}"
        for ci, ch in enumerate(label):
            if ci < 7:
                canvas[row][ci] = ch

    lines = [f"  Gen 0 {' ' * (len(best_sampled) - 6)} Gen {n}"]
    lines.append(f"  {'─' * (len(best_sampled) + 7)}")
    for row in canvas:
        lines.append("  " + "".join(row))
    lines.append(f"  # = Best fitness   . = Average fitness")

    return lines


# ─── PROBLEM 1: STRING MATCHING ───────────────────────────────────────────────

class StringEvolver(GeneticAlgorithm):
    """Evolve a population of random strings to match a target string."""

    CHARS = " ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789!@#$%&*"

    def __init__(self, target, **kwargs):
        self.target = target
        self.target_len = len(target)
        kwargs.setdefault('pop_size', 150)
        kwargs.setdefault('mutation_rate', 0.02)
        kwargs.setdefault('crossover_rate', 0.9)
        super().__init__(**kwargs)
        self._init_population()

    def _init_population(self):
        self.population = []
        for _ in range(self.pop_size):
            genes = [random.choice(self.CHARS) for _ in range(self.target_len)]
            self.population.append(Individual(genes))
        self.fitness_func = self._fitness
        self.crossover_func = self._crossover
        self.mutate_func = self._mutate
        self.termination_func = self._is_solved

    def _fitness(self, genes):
        score = 0
        for i, g in enumerate(genes):
            if g == self.target[i]:
                score += 1
        return score / self.target_len

    def _crossover(self, p1, p2):
        point = random.randint(1, len(p1.genes) - 1)
        c1 = p1.genes[:point] + p2.genes[point:]
        c2 = p2.genes[:point] + p1.genes[point:]
        return c1, c2

    def _mutate(self, individual):
        for i in range(len(individual.genes)):
            if random.random() < self.mutation_rate:
                individual.genes[i] = random.choice(self.CHARS)

    def _is_solved(self, individual):
        return individual.fitness >= 1.0

    def get_result_string(self):
        if self.best_individual:
            return "".join(self.best_individual.genes)
        return ""


def demo_string_matching():
    """Demonstrate string evolution."""
    print("\n" + "=" * 55)
    print("  PROBLEM 1: STRING MATCHING (Evolve target string)")
    print("=" * 55)
    target = "Hello World! GA is amazing."
    print(f"  Target: \"{target}\"")
    print(f"  Search space: {len(StringEvolver.CHARS)}^{len(target)} = {len(StringEvolver.CHARS)**len(target):.2e}")
    print()

    ga = StringEvolver(target, pop_size=200, mutation_rate=0.03, elitism_count=3)
    best = ga.run(generations=500, verbose=True)

    result = ga.get_result_string()
    matched = sum(a == b for a, b in zip(result, target))
    print(f"\n  Best evolved: \"{result}\"")
    print(f"  Characters matched: {matched}/{len(target)} ({matched/len(target)*100:.1f}%)")

    lines = fitness_progress_ascii(ga.history, width=50, height=10)
    print("\n  Fitness Progress:")
    for line in lines:
        print(line)

    return ga


# ─── PROBLEM 2: TRAVELING SALESMAN PROBLEM ────────────────────────────────────

class TSPSolver(GeneticAlgorithm):
    """Solve the Traveling Salesman Problem using a genetic algorithm.

    Finds the shortest route visiting all cities exactly once.
    Uses order crossover (OX) and swap/inversion mutation.
    """

    def __init__(self, cities, **kwargs):
        """
        Args:
            cities: Dict mapping city name -> (x, y) coordinates
        """
        self.city_names = list(cities.keys())
        self.cities = cities
        self.n_cities = len(self.city_names)
        kwargs.setdefault('pop_size', 100)
        kwargs.setdefault('mutation_rate', 0.15)
        super().__init__(**kwargs)
        self._init_population()

    def _init_population(self):
        self.population = []
        for _ in range(self.pop_size):
            route = self.city_names[:]
            random.shuffle(route)
            self.population.append(Individual(route))
        self.fitness_func = self._fitness
        self.crossover_func = self._order_crossover
        self.mutate_func = self._mutate

    def _total_distance(self, route):
        """Calculate total distance of a route (round trip)."""
        total = 0.0
        for i in range(len(route)):
            c1 = self.cities[route[i]]
            c2 = self.cities[route[(i + 1) % len(route)]]
            total += math.sqrt((c1[0] - c2[0]) ** 2 + (c1[1] - c2[1]) ** 2)
        return total

    def _fitness(self, genes):
        """Fitness is inverse of total distance (shorter = better)."""
        dist = self._total_distance(genes)
        return 1.0 / dist if dist > 0 else 0

    def _order_crossover(self, p1, p2):
        """Order Crossover (OX) - preserves relative order of cities."""
        n = len(p1.genes)
        start = random.randint(0, n - 2)
        end = random.randint(start + 1, n - 1)

        # Child 1
        child1 = [None] * n
        child1[start:end + 1] = p1.genes[start:end + 1]
        remaining = [g for g in p2.genes if g not in child1[start:end + 1]]
        idx = (end + 1) % n
        for gene in remaining:
            child1[idx] = gene
            idx = (idx + 1) % n

        # Child 2
        child2 = [None] * n
        child2[start:end + 1] = p2.genes[start:end + 1]
        remaining2 = [g for g in p1.genes if g not in child2[start:end + 1]]
        idx2 = (end + 1) % n
        for gene in remaining2:
            child2[idx2] = gene
            idx2 = (idx2 + 1) % n

        return child1, child2

    def _mutate(self, individual):
        """Apply swap or inversion mutation."""
        if random.random() < 0.5:
            # Swap mutation
            i, j = random.sample(range(len(individual.genes)), 2)
            individual.genes[i], individual.genes[j] = individual.genes[j], individual.genes[i]
        else:
            # Inversion mutation
            i, j = sorted(random.sample(range(len(individual.genes)), 2))
            individual.genes[i:j + 1] = reversed(individual.genes[i:j + 1])

    def get_best_route_and_distance(self):
        """Return the best route and its total distance."""
        if self.best_individual:
            route = self.best_individual.genes
            dist = self._total_distance(route)
            return route, dist
        return [], 0


def demo_tsp():
    """Demonstrate TSP solver with famous world cities."""
    print("\n" + "=" * 55)
    print("  PROBLEM 2: TRAVELING SALESMAN PROBLEM")
    print("=" * 55)

    cities = {
        "Karachi": (25, 67), "Lahore": (31, 74), "Islamabad": (33, 73),
        "Quetta": (30, 67), "Peshawar": (34, 71), "Multan": (30, 71),
        "Faisalabad": (31, 73), "Sialkot": (32, 74),
        "Delhi": (28, 77), "Mumbai": (19, 72),
        "Dubai": (25, 55), "Riyadh": (24, 46),
        "Istanbul": (41, 28), "London": (51, 0),
        "Tokyo": (35, 139), "New York": (40, -74),
    }

    print(f"  Cities: {len(cities)}")
    print(f"  Objective: Find shortest route visiting all cities")
    print()

    ga = TSPSolver(cities, pop_size=120, mutation_rate=0.2, elitism_count=3, tournament_size=5)
    best = ga.run(generations=300, verbose=True)

    route, dist = ga.get_best_route_and_distance()
    print(f"\n  Best route ({dist:.1f} units):")
    print(f"  {' -> '.join(route)} -> {route[0]}")

    lines = fitness_progress_ascii(ga.history, width=50, height=8)
    print("\n  Fitness Progress (1/distance):")
    for line in lines:
        print(line)

    return ga


# ─── PROBLEM 3: FUNCTION OPTIMIZATION ─────────────────────────────────────────

class FunctionOptimizer:
    """Find the minimum or maximum of a mathematical function using GA.

    Works with any real-valued function in n dimensions.
    """

    def __init__(self, func, bounds, minimize=True, **kwargs):
        """
        Args:
            func: Function to optimize, takes a list of floats, returns a float
            bounds: List of (min, max) tuples for each dimension
            minimize: If True, find minimum; if False, find maximum
        """
        self.func = func
        self.bounds = bounds
        self.dimensions = len(bounds)
        self.minimize = minimize
        kwargs.setdefault('pop_size', 100)
        kwargs.setdefault('mutation_rate', 0.1)
        kwargs.setdefault('crossover_rate', 0.9)

        self.ga = GeneticAlgorithm(**kwargs)
        self.ga._init_population()
        self.ga.fitness_func = self._fitness
        self.ga.crossover_func = self._blend_crossover
        self.ga.mutate_func = self._gaussian_mutate
        self.ga.history = []
        self.ga.best_individual = None

    def _init_ga_population(self):
        self.ga.population = []
        for _ in range(self.ga.pop_size):
            genes = [random.uniform(b[0], b[1]) for b in self.bounds]
            self.ga.population.append(Individual(genes))

    def _fitness(self, genes):
        try:
            value = self.func(genes)
            if math.isnan(value) or math.isinf(value):
                return -1e10
            return -value if self.minimize else value
        except Exception:
            return -1e10

    def _blend_crossover(self, p1, p2):
        """Blend crossover (BLX-alpha) for real-valued genes."""
        alpha = 0.5
        c1, c2 = [], []
        for i in range(len(p1.genes)):
            lo = min(p1.genes[i], p2.genes[i]) - alpha * abs(p1.genes[i] - p2.genes[i])
            hi = max(p1.genes[i], p2.genes[i]) + alpha * abs(p1.genes[i] - p2.genes[i])
            c1.append(max(self.bounds[i][0], min(self.bounds[i][1], random.uniform(lo, hi))))
            c2.append(max(self.bounds[i][0], min(self.bounds[i][1], random.uniform(lo, hi))))
        return c1, c2

    def _gaussian_mutate(self, individual):
        """Gaussian mutation for real-valued genes."""
        for i in range(len(individual.genes)):
            if random.random() < self.ga.mutation_rate:
                range_size = self.bounds[i][1] - self.bounds[i][0]
                sigma = range_size * 0.1
                individual.genes[i] += random.gauss(0, sigma)
                individual.genes[i] = max(self.bounds[i][0], min(self.bounds[i][1], individual.genes[i]))

    def run(self, generations=200, verbose=True):
        """Run the optimizer."""
        self._init_ga_population()
        best = self.ga.run(generations=generations, verbose=verbose)
        optimal_value = self.func(best.genes)
        return best.genes, optimal_value

    def get_history(self):
        return self.ga.history


def demo_function_optimization():
    """Demonstrate function optimization."""
    print("\n" + "=" * 55)
    print("  PROBLEM 3: FUNCTION OPTIMIZATION")
    print("=" * 55)

    # Rastrigin function (2D) - minimum at (0, 0) = 0
    def rastrigin(x):
        A = 10
        return A * len(x) + sum([(xi ** 2 - A * math.cos(2 * math.pi * xi)) for xi in x])

    print("\n  Function: Rastrigin f(x,y) = 20 + x^2 - 10cos(2pi*x) + y^2 - 10cos(2pi*y)")
    print("  Global minimum: f(0, 0) = 0")
    print("  Search bounds: [-5.12, 5.12] for each dimension")
    print()

    opt = FunctionOptimizer(
        rastrigin,
        bounds=[(-5.12, 5.12), (-5.12, 5.12)],
        minimize=True,
        pop_size=150,
        mutation_rate=0.15,
    )
    best_genes, best_val = opt.run(generations=200, verbose=True)

    print(f"\n  Best found: f({best_genes[0]:.6f}, {best_genes[1]:.6f}) = {best_val:.6f}")
    print(f"  Distance from global min: {math.sqrt(best_genes[0]**2 + best_genes[1]**2):.8f}")

    lines = fitness_progress_ascii(opt.get_history(), width=50, height=8)
    print("\n  Fitness Progress:")
    for line in lines:
        print(line)

    # Sphere function demo
    print("\n  --- Bonus: Sphere Function ---")
    def sphere(x):
        return sum(xi ** 2 for xi in x)

    print("  Function: Sphere f(x,y) = x^2 + y^2")
    print("  Global minimum: f(0, 0) = 0")

    opt2 = FunctionOptimizer(sphere, bounds=[(-10, 10), (-10, 10)], minimize=True, pop_size=80)
    best2, val2 = opt2.run(generations=100, verbose=True)
    print(f"\n  Best found: f({best2[0]:.8f}, {best2[1]:.8f}) = {val2:.10f}")

    return opt


# ─── PROBLEM 4: KNAPSACK PROBLEM ──────────────────────────────────────────────

class KnapsackSolver(GeneticAlgorithm):
    """Solve the 0/1 Knapsack Problem using genetic algorithm.

    Each gene is 0 or 1 (exclude/include item).
    Maximizes total value while staying within weight capacity.
    """

    def __init__(self, items, capacity, **kwargs):
        """
        Args:
            items: List of (name, value, weight) tuples
            capacity: Maximum weight the knapsack can hold
        """
        self.items = items
        self.capacity = capacity
        self.n_items = len(items)
        kwargs.setdefault('pop_size', 100)
        kwargs.setdefault('mutation_rate', 0.02)
        super().__init__(**kwargs)
        self._init_population()

    def _init_population(self):
        self.population = []
        for _ in range(self.pop_size):
            genes = [random.randint(0, 1) for _ in range(self.n_items)]
            self.population.append(Individual(genes))
        self.fitness_func = self._fitness
        self.crossover_func = self._uniform_crossover
        self.mutate_func = self._mutate

    def _total_value_and_weight(self, genes):
        """Calculate total value and weight for a selection."""
        value = 0
        weight = 0
        for i, gene in enumerate(genes):
            if gene == 1:
                value += self.items[i][1]
                weight += self.items[i][2]
        return value, weight

    def _fitness(self, genes):
        """Fitness is total value, with penalty for exceeding capacity."""
        value, weight = self._total_value_and_weight(genes)
        if weight > self.capacity:
            # Penalize overweight solutions heavily
            penalty = (weight - self.capacity) * 2
            return max(0, value - penalty)
        return value

    def _uniform_crossover(self, p1, p2):
        """Uniform crossover - each gene has 50% chance from each parent."""
        c1, c2 = [], []
        for i in range(len(p1.genes)):
            if random.random() < 0.5:
                c1.append(p1.genes[i])
                c2.append(p2.genes[i])
            else:
                c1.append(p2.genes[i])
                c2.append(p1.genes[i])
        return c1, c2

    def _mutate(self, individual):
        """Flip mutation - randomly flip 0/1 genes."""
        for i in range(len(individual.genes)):
            if random.random() < self.mutation_rate:
                individual.genes[i] = 1 - individual.genes[i]

    def get_best_selection(self):
        """Return selected items, total value, and total weight."""
        if self.best_individual:
            selected = []
            for i, gene in enumerate(self.best_individual.genes):
                if gene == 1:
                    selected.append(self.items[i])
            value, weight = self._total_value_and_weight(self.best_individual.genes)
            return selected, value, weight
        return [], 0, 0


def demo_knapsack():
    """Demonstrate knapsack problem solver."""
    print("\n" + "=" * 55)
    print("  PROBLEM 4: 0/1 KNAPSACK PROBLEM")
    print("=" * 55)

    items = [
        ("Laptop", 800, 3.0),
        ("Camera", 500, 1.5),
        ("Phone", 600, 0.5),
        ("Headphones", 200, 0.3),
        ("Tablet", 400, 1.0),
        ("Book", 50, 0.8),
        ("Watch", 300, 0.2),
        ("Charger", 100, 0.4),
        ("Power Bank", 150, 0.6),
        ("Water Bottle", 30, 0.7),
        ("Snacks", 40, 0.5),
        ("Umbrella", 60, 0.8),
        ("Jacket", 250, 1.2),
        ("Sunglasses", 180, 0.1),
        ("Wallet", 120, 0.2),
    ]

    capacity = 5.0
    total_value = sum(item[1] for item in items)
    total_weight = sum(item[2] for item in items)

    print(f"  Items: {len(items)} (total value: ${total_value}, total weight: {total_weight:.1f}kg)")
    print(f"  Knapsack capacity: {capacity:.1f}kg")
    print()

    ga = KnapsackSolver(items, capacity, pop_size=150, mutation_rate=0.03, elitism_count=3)
    best = ga.run(generations=300, verbose=True)

    selected, value, weight = ga.get_best_selection()
    print(f"\n  Optimal selection (Value: ${value}, Weight: {weight:.1f}kg):")
    print(f"  {'Item':>15} | {'Value':>8} | {'Weight':>8}")
    print(f"  {'-'*15} | {'-'*8} | {'-'*8}")
    for name, v, w in selected:
        print(f"  {name:>15} | ${v:>7} | {w:>7.1f}kg")

    lines = fitness_progress_ascii(ga.history, width=50, height=8)
    print("\n  Fitness Progress:")
    for line in lines:
        print(line)

    return ga


def demo():
    """Run all genetic algorithm demonstrations."""
    print("=" * 60)
    print("  GENETIC ALGORITHM TOOLKIT")
    print("  Nature-inspired optimization - Pure Python!")
    print("=" * 60)
    print()
    print("  Features:")
    print("    - Tournament selection, elitism, multiple crossover types")
    print("    - String Matching, TSP, Function Optimization, Knapsack")
    print("    - ASCII fitness progress charts")
    print()

    demo_string_matching()
    demo_tsp()
    demo_function_optimization()
    demo_knapsack()

    print("\n" + "=" * 60)
    print("  All 4 optimization problems solved!")
    print("=" * 60)


if __name__ == "__main__":
    demo()
