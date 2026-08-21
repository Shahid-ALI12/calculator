"""
Data Simulator - Generate & Visualize Real-World Datasets

Simulates various data distributions and patterns commonly used
in statistics, machine learning, and data science education.
All visualizations are in ASCII art. No external dependencies!
"""

import math
import random


# ─── RANDOM NUMBER GENERATORS ───────────────────────────────────────────────

def box_muller_transform():
    """Generate a standard normal random number using Box-Muller transform.
    
    Returns a value from N(0, 1) distribution.
    """
    u1 = random.random()
    while u1 == 0:
        u1 = random.random()
    u2 = random.random()
    z0 = math.sqrt(-2.0 * math.log(u1)) * math.cos(2.0 * math.pi * u2)
    return z0


def normal_random(mean=0.0, std_dev=1.0):
    """Generate a normally distributed random number."""
    return mean + std_dev * box_muller_transform()


def exponential_random(lam=1.0):
    """Generate an exponentially distributed random number."""
    u = random.random()
    while u == 0:
        u = random.random()
    return -math.log(u) / lam


def poisson_random(lam=1.0):
    """Generate a Poisson-distributed random number using Knuth's algorithm."""
    L = math.exp(-lam)
    k = 0
    p = 1.0
    while p > L:
        k += 1
        p *= random.random()
    return k - 1


def uniform_random(a=0.0, b=1.0):
    """Generate a uniformly distributed random number in [a, b]."""
    return a + (b - a) * random.random()


# ─── DATA GENERATORS ─────────────────────────────────────────────────────────

def generate_normal(n=1000, mean=0.0, std_dev=1.0):
    """Generate n samples from a normal distribution.
    
    Returns list of floats.
    """
    return [normal_random(mean, std_dev) for _ in range(n)]


def generate_linear(n=100, slope=2.0, intercept=5.0, noise=2.0):
    """Generate linear regression data: y = slope*x + intercept + noise.
    
    Returns list of (x, y) tuples.
    """
    data = []
    for i in range(n):
        x = uniform_random(0, 100)
        y = slope * x + intercept + normal_random(0, noise)
        data.append((x, y))
    return data


def generate_clusters(n=300, n_clusters=3, spread=2.0):
    """Generate clustered data points.
    
    Returns list of (x, y, cluster_id) tuples.
    """
    # Generate cluster centers
    centers = [(uniform_random(-20, 20), uniform_random(-20, 20)) for _ in range(n_clusters)]
    points = []
    points_per_cluster = n // n_clusters
    
    for cid, (cx, cy) in enumerate(centers):
        for _ in range(points_per_cluster):
            x = cx + normal_random(0, spread)
            y = cy + normal_random(0, spread)
            points.append((x, y, cid))
    
    return points


def generate_time_series(n=100, trend=0.1, seasonality_amp=5.0, seasonality_period=12, noise_level=1.0):
    """Generate a time series with trend, seasonality, and noise.
    
    Formula: y = trend*t + seasonality_amp*sin(2*pi*t/period) + noise
    
    Returns list of (time, value) tuples.
    """
    data = []
    for t in range(n):
        value = (trend * t + 
                 seasonality_amp * math.sin(2 * math.pi * t / seasonality_period) + 
                 normal_random(0, noise_level))
        data.append((t, value))
    return data


def generate_classification_data(n=200, n_features=2, n_classes=2):
    """Generate 2D classification data with class labels.
    
    Creates separated clusters for each class.
    
    Returns list of (x1, x2, label) tuples.
    """
    data = []
    points_per_class = n // n_classes
    
    for label in range(n_classes):
        cx = label * 10 - (n_classes * 5) + 5
        cy = (label * 7) % 15 - 5
        for _ in range(points_per_class):
            x1 = cx + normal_random(0, 2.5)
            x2 = cy + normal_random(0, 2.5)
            data.append((x1, x2, label))
    
    return data


def generate_correlated(n=500, correlation=0.8):
    """Generate two correlated variables with specified correlation.
    
    Uses Cholesky decomposition approach.
    
    Returns list of (x, y) tuples.
    """
    data = []
    # Cholesky factor
    a = correlation
    l11 = 1.0
    l21 = a
    l22 = math.sqrt(1 - a * a)
    
    for _ in range(n):
        z1 = box_muller_transform()
        z2 = box_muller_transform()
        x = l11 * z1
        y = l21 * z1 + l22 * z2
        data.append((x, y))
    
    return data


def generate_poisson_data(n=1000, lam=3.0):
    """Generate Poisson-distributed count data.
    
    Returns list of integer counts.
    """
    return [poisson_random(lam) for _ in range(n)]


def generate_exponential_data(n=1000, lam=0.5):
    """Generate exponentially distributed data.
    
    Returns list of float values.
    """
    return [exponential_random(lam) for _ in range(n)]


def generate_monte_carlo_pi(n=10000):
    """Estimate Pi using Monte Carlo method.
    
    Randomly sample points in a unit square, count how many fall
    inside the inscribed circle. Pi ~ 4 * (inside / total)
    
    Returns (estimated_pi, points_inside, total_points, points_list)
    """
    inside = 0
    points = []
    for _ in range(n):
        x = uniform_random(-1, 1)
        y = uniform_random(-1, 1)
        in_circle = x * x + y * y <= 1
        if in_circle:
            inside += 1
        points.append((x, y, in_circle))
    
    pi_estimate = 4.0 * inside / n
    return pi_estimate, inside, n, points


# ─── STATISTICS ──────────────────────────────────────────────────────────────

def compute_stats(data):
    """Compute basic descriptive statistics for a list of numbers.
    
    Returns dict with mean, median, mode, std_dev, variance, min, max,
    quartiles, skewness, kurtosis.
    """
    n = len(data)
    if n == 0:
        return {}
    
    sorted_data = sorted(data)
    
    # Central tendency
    mean = sum(data) / n
    
    if n % 2 == 0:
        median = (sorted_data[n // 2 - 1] + sorted_data[n // 2]) / 2
    else:
        median = sorted_data[n // 2]
    
    # Mode
    from collections import Counter
    counts = Counter(data)
    max_count = max(counts.values())
    mode = [k for k, v in counts.items() if v == max_count]
    
    # Dispersion
    variance = sum((x - mean) ** 2 for x in data) / n
    std_dev = math.sqrt(variance)
    
    # Range
    data_min = sorted_data[0]
    data_max = sorted_data[-1]
    
    # Quartiles
    q1 = sorted_data[n // 4]
    q3 = sorted_data[3 * n // 4]
    iqr = q3 - q1
    
    # Skewness
    if std_dev > 0 and n > 2:
        m3 = sum((x - mean) ** 3 for x in data) / n
        skewness = m3 / (std_dev ** 3)
    else:
        skewness = 0
    
    # Kurtosis (excess)
    if std_dev > 0 and n > 3:
        m4 = sum((x - mean) ** 4 for x in data) / n
        kurtosis = m4 / (std_dev ** 4) - 3
    else:
        kurtosis = 0
    
    return {
        'count': n,
        'mean': mean,
        'median': median,
        'mode': mode,
        'std_dev': std_dev,
        'variance': variance,
        'min': data_min,
        'max': data_max,
        'range': data_max - data_min,
        'q1': q1,
        'q3': q3,
        'iqr': iqr,
        'skewness': skewness,
        'kurtosis': kurtosis,
    }


def linear_regression(data):
    """Perform simple linear regression on (x, y) data points.
    
    Returns dict with slope, intercept, r_squared, equation string.
    """
    n = len(data)
    if n < 2:
        return None
    
    sum_x = sum(p[0] for p in data)
    sum_y = sum(p[1] for p in data)
    sum_xy = sum(p[0] * p[1] for p in data)
    sum_x2 = sum(p[0] ** 2 for p in data)
    
    denom = n * sum_x2 - sum_x ** 2
    if denom == 0:
        return None
    
    slope = (n * sum_xy - sum_x * sum_y) / denom
    intercept = (sum_y - slope * sum_x) / n
    
    # R-squared
    y_mean = sum_y / n
    ss_tot = sum((p[1] - y_mean) ** 2 for p in data)
    ss_res = sum((p[1] - (slope * p[0] + intercept)) ** 2 for p in data)
    r_squared = 1 - ss_res / ss_tot if ss_tot > 0 else 0
    
    sign = '+' if intercept >= 0 else '-'
    equation = f"y = {slope:.3f}x {sign} {abs(intercept):.3f}"
    
    return {
        'slope': slope,
        'intercept': intercept,
        'r_squared': r_squared,
        'equation': equation,
        'n': n,
    }


# ─── ASCII VISUALIZATIONS ────────────────────────────────────────────────────

def ascii_histogram(data, width=50, height=12, title=""):
    """Render a histogram as ASCII bar chart.
    
    Args:
        data: List of numeric values
        width: Chart width
        height: Chart height
        title: Optional title
    
    Returns list of strings.
    """
    if not data:
        return ["  No data."]
    
    n_bins = min(20, max(5, len(data) // 20))
    data_min = min(data)
    data_max = max(data)
    data_range = data_max - data_min
    
    if data_range == 0:
        data_range = 1.0
    
    # Create bins
    bins = [0] * n_bins
    for val in data:
        idx = int((val - data_min) / data_range * n_bins)
        idx = min(idx, n_bins - 1)
        bins[idx] += 1
    
    max_count = max(bins)
    if max_count == 0:
        max_count = 1
    
    lines = []
    if title:
        lines.append(f"  {title}")
    
    # Draw bars
    for row in range(height, 0, -1):
        threshold = (row / height) * max_count
        line = "  "
        for count in bins:
            if count >= threshold:
                fill_len = min(width // n_bins - 1, max(1, int(width * count / max_count / n_bins)))
                line += "#" * fill_len + " "
            else:
                line += " " * (width // n_bins)
        lines.append(line.rstrip())
    
    # X-axis
    lines.append("  " + "-" * width)
    
    # Value labels
    label_line = "  "
    for i in range(n_bins):
        val = data_min + (i + 0.5) * data_range / n_bins
        label = f"{val:.1f}"
        label_line += label[:width // n_bins].ljust(width // n_bins)
    lines.append(label_line.rstrip())
    
    return lines


def ascii_scatter(data, width=60, height=20, title=""):
    """Render a 2D scatter plot as ASCII art.
    
    Args:
        data: List of (x, y) tuples
        width, height: Display dimensions
    
    Returns list of strings.
    """
    if not data:
        return ["  No data."]
    
    lines = []
    if title:
        lines.append(f"  {title}")
    
    xs = [p[0] for p in data]
    ys = [p[1] for p in data]
    
    x_min, x_max = min(xs), max(xs)
    y_min, y_max = min(ys), max(ys)
    x_range = x_max - x_min if x_max != x_min else 1
    y_range = y_max - y_min if y_max != y_min else 1
    
    canvas = [[' ' for _ in range(width)] for _ in range(height)]
    
    for x, y in data:
        col = int((x - x_min) / x_range * (width - 1))
        row = height - 1 - int((y - y_min) / y_range * (height - 1))
        col = max(0, min(width - 1, col))
        row = max(0, min(height - 1, row))
        canvas[row][col] = '*'
    
    for row in canvas:
        lines.append("  " + "".join(row))
    
    return lines


def ascii_scatter_classified(data, width=60, height=20, title=""):
    """Render classified 2D scatter plot with different markers per class.
    
    Args:
        data: List of (x, y, class_id) tuples
    
    Returns list of strings.
    """
    if not data:
        return ["  No data."]
    
    lines = []
    if title:
        lines.append(f"  {title}")
    
    markers = ['*', '#', '@', '+', 'o', '%']
    
    xs = [p[0] for p in data]
    ys = [p[1] for p in data]
    
    x_min, x_max = min(xs), max(xs)
    y_min, y_max = min(ys), max(ys)
    x_range = x_max - x_min if x_max != x_min else 1
    y_range = y_max - y_min if y_max != y_min else 1
    
    canvas = [[' ' for _ in range(width)] for _ in range(height)]
    
    for x, y, cid in data:
        col = int((x - x_min) / x_range * (width - 1))
        row = height - 1 - int((y - y_min) / y_range * (height - 1))
        col = max(0, min(width - 1, col))
        row = max(0, min(height - 1, row))
        marker = markers[cid % len(markers)]
        canvas[row][col] = marker
    
    for row in canvas:
        lines.append("  " + "".join(row))
    
    # Legend
    classes = sorted(set(p[2] for p in data))
    legend = "  Classes: " + ", ".join(f"{c}={markers[c % len(markers)]}" for c in classes)
    lines.append(legend)
    
    return lines


def ascii_line_chart(data, width=60, height=15, title=""):
    """Render a line chart from (x, y) data as ASCII art.
    
    Returns list of strings.
    """
    if not data:
        return ["  No data."]
    
    lines = []
    if title:
        lines.append(f"  {title}")
    
    xs = [p[0] for p in data]
    ys = [p[1] for p in data]
    
    y_min, y_max = min(ys), max(ys)
    y_range = y_max - y_min if y_max != y_min else 1
    
    canvas = [[' ' for _ in range(width)] for _ in range(height)]
    
    for x_val, y_val in data:
        col = int((x_val - xs[0]) / (xs[-1] - xs[0]) * (width - 1)) if xs[-1] != xs[0] else 0
        row = height - 1 - int((y_val - y_min) / y_range * (height - 1))
        col = max(0, min(width - 1, col))
        row = max(0, min(height - 1, row))
        canvas[row][col] = '#' 

    for row in canvas:
        lines.append("  " + "".join(row))
    
    return lines


def ascii_box_plot(data_sets, labels=None, width=60):
    """Render ASCII box plots for multiple datasets.
    
    Args:
        data_sets: List of lists of numeric values
        labels: Optional list of labels
    
    Returns list of strings.
    """
    if not data_sets:
        return ["  No data."]
    
    if labels is None:
        labels = [f"Set {i+1}" for i in range(len(data_sets))]
    
    all_vals = [v for ds in data_sets for v in ds]
    global_min = min(all_vals)
    global_max = max(all_vals)
    global_range = global_max - global_min if global_max != global_min else 1
    
    plot_width = width - 20
    
    lines = []
    lines.append(f"  {'Label':>10} | {'Min':>7} | {'Q1':>7} | {'Med':>7} | {'Q3':>7} | {'Max':>7} | Box Plot")
    lines.append(f"  {'-'*10} | {'-'*7} | {'-'*7} | {'-'*7} | {'-'*7} | {'-'*7} | {'-'*plot_width}")
    
    for ds, label in zip(data_sets, labels):
        stats = compute_stats(ds)
        
        def to_pos(val):
            return int((val - global_min) / global_range * (plot_width - 1))
        
        q1_pos = to_pos(stats['q1'])
        med_pos = to_pos(stats['median'])
        q3_pos = to_pos(stats['q3'])
        min_pos = to_pos(stats['min'])
        max_pos = to_pos(stats['max'])
        
        # Build box plot string
        box = [' '] * plot_width
        # Whiskers
        for i in range(min_pos, q1_pos):
            box[i] = '-'
        for i in range(q3_pos, max_pos + 1):
            box[i] = '-'
        # Box
        for i in range(q1_pos, q3_pos + 1):
            box[i] = '='
        # Median
        if 0 <= med_pos < plot_width:
            box[med_pos] = '|'
        # Min/max markers
        if 0 <= min_pos < plot_width:
            box[min_pos] = '<'
        if 0 <= max_pos < plot_width:
            box[max_pos] = '>'
        
        box_str = "".join(box)
        lines.append(f"  {label:>10} | {stats['min']:>7.1f} | {stats['q1']:>7.1f} | {stats['median']:>7.1f} | {stats['q3']:>7.1f} | {stats['max']:>7.1f} | {box_str}")
    
    return lines


def demo():
    """Run all data simulation demonstrations."""
    print("=" * 65)
    print("  DATA SIMULATOR - Generate & Visualize Real-World Datasets")
    print("  Statistics, distributions, regression, clustering & more!")
    print("=" * 65)
    print()
    
    # 1. Normal Distribution
    print("[1] NORMAL DISTRIBUTION")
    random.seed(42)
    normal_data = generate_normal(2000, mean=50, std_dev=10)
    stats = compute_stats(normal_data)
    print(f"  N=2000, Mean=50, StdDev=10")
    print(f"  Sample stats: Mean={stats['mean']:.2f}, StdDev={stats['std_dev']:.2f}, Median={stats['median']:.2f}")
    print(f"  Skewness={stats['skewness']:.4f}, Kurtosis={stats['kurtosis']:.4f}")
    for line in ascii_histogram(normal_data, width=50, height=10, title="Normal(50, 10)"):
        print(line)
    print()
    
    # 2. Linear Regression
    print("[2] LINEAR REGRESSION DATA")
    linear_data = generate_linear(100, slope=2.5, intercept=10, noise=5.0)
    reg = linear_regression(linear_data)
    print(f"  True: y = 2.5x + 10")
    print(f"  Fitted: {reg['equation']}")
    print(f"  R-squared: {reg['r_squared']:.4f}")
    for line in ascii_scatter(linear_data, width=55, height=15, title="Linear Data with Regression"):
        print(line)
    print()
    
    # 3. Clusters
    print("[3] CLUSTERED DATA (K-Means style)")
    random.seed(123)
    cluster_data = generate_clusters(300, n_clusters=4, spread=3.0)
    for line in ascii_scatter_classified(cluster_data, width=55, height=18, title="4 Clusters"):
        print(line)
    print()
    
    # 4. Time Series
    print("[4] TIME SERIES (Trend + Seasonality + Noise)")
    ts_data = generate_time_series(60, trend=0.5, seasonality_amp=8.0, seasonality_period=12, noise_level=2.0)
    for line in ascii_line_chart(ts_data, width=55, height=12, title="Time Series (60 points)"):
        print(line)
    print()
    
    # 5. Classification Data
    print("[5] CLASSIFICATION DATA (2 classes)")
    random.seed(77)
    cls_data = generate_classification_data(200, n_classes=3)
    for line in ascii_scatter_classified(cls_data, width=55, height=16, title="3-Class Classification"):
        print(line)
    print()
    
    # 6. Correlated Data
    print("[6] CORRELATED DATA")
    corr_data = generate_correlated(500, correlation=0.85)
    for line in ascii_scatter(corr_data, width=50, height=18, title="Correlation r=0.85"):
        print(line)
    print()
    
    # 7. Poisson Distribution
    print("[7] POISSON DISTRIBUTION (lambda=3)")
    poisson_data = generate_poisson_data(1000, lam=3.0)
    stats_p = compute_stats(poisson_data)
    print(f"  N=1000, Lambda=3.0")
    print(f"  Sample Mean={stats_p['mean']:.3f} (theoretical: 3.0)")
    print(f"  Sample Variance={stats_p['variance']:.3f} (theoretical: 3.0)")
    for line in ascii_histogram(poisson_data, width=50, height=10, title="Poisson(3)"):
        print(line)
    print()
    
    # 8. Box Plots
    print("[8] BOX PLOTS COMPARISON")
    set_a = generate_normal(200, mean=20, std_dev=5)
    set_b = generate_normal(200, mean=35, std_dev=8)
    set_c = generate_normal(200, mean=50, std_dev=4)
    for line in ascii_box_plot([set_a, set_b, set_c], labels=["Group A", "Group B", "Group C"], width=55):
        print(line)
    print()
    
    # 9. Monte Carlo Pi
    print("[9] MONTE CARLO PI ESTIMATION")
    pi_est, inside, total, _ = generate_monte_carlo_pi(5000)
    print(f"  Points: {total}, Inside circle: {inside}")
    print(f"  Estimated Pi: {pi_est:.6f}")
    print(f"  Actual Pi:    {math.pi:.6f}")
    print(f"  Error:        {abs(pi_est - math.pi):.6f} ({abs(pi_est - math.pi)/math.pi*100:.3f}%)")
    print()
    
    # 10. Exponential Distribution
    print("[10] EXPONENTIAL DISTRIBUTION (lambda=0.5)")
    exp_data = generate_exponential_data(1000, lam=0.5)
    stats_e = compute_stats(exp_data)
    print(f"  N=1000, Lambda=0.5")
    print(f"  Sample Mean={stats_e['mean']:.3f} (theoretical: 2.0)")
    print(f"  Sample StdDev={stats_e['std_dev']:.3f} (theoretical: 2.0)")
    for line in ascii_histogram(exp_data, width=50, height=10, title="Exponential(0.5)"):
        print(line)
    
    print("\n" + "=" * 65)
    print("  All 10 data simulations completed!")
    print("=" * 65)


if __name__ == "__main__":
    demo()
