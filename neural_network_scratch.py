"""
Neural Network from Scratch - No external dependencies!
Implements a feedforward neural network with backpropagation,
supporting XOR, AND, OR logic gates, digit-like patterns,
and a simple handwriting-style classifier demo.

Uses only Python built-in: math, random, copy
"""

import math
import random
import copy


def sigmoid(x):
    """Sigmoid activation function with overflow protection."""
    if x >= 0:
        z = math.exp(-x)
        return 1.0 / (1.0 + z)
    else:
        z = math.exp(x)
        return z / (1.0 + z)


def sigmoid_derivative(output):
    """Derivative of sigmoid given the output (not input)."""
    return output * (1.0 - output)


def relu(x):
    """ReLU activation function."""
    return max(0.0, x)


def relu_derivative(x):
    """Derivative of ReLU."""
    return 1.0 if x > 0 else 0.0


def tanh_act(x):
    """Hyperbolic tangent activation."""
    return math.tanh(x)


def tanh_derivative(output):
    """Derivative of tanh given output."""
    return 1.0 - output * output


def mse_loss(predicted, expected):
    """Mean Squared Error loss for a single sample."""
    total = 0.0
    for p, e in zip(predicted, expected):
        total += (p - e) ** 2
    return total / len(predicted)


def cross_entropy_loss(predicted, expected):
    """Binary cross-entropy loss for a single sample."""
    eps = 1e-15
    total = 0.0
    for p, e in zip(predicted, expected):
        p_clamped = max(eps, min(1 - eps, p))
        if e == 1:
            total -= math.log(p_clamped)
        else:
            total -= math.log(1 - p_clamped)
    return total / len(predicted)


class DenseLayer:
    """A fully connected (dense) neural network layer."""

    def __init__(self, input_size, output_size, activation="sigmoid"):
        self.input_size = input_size
        self.output_size = output_size
        self.activation_name = activation

        # Xavier/Glorot initialization
        limit = math.sqrt(6.0 / (input_size + output_size))
        self.weights = [
            [random.uniform(-limit, limit) for _ in range(input_size)]
            for _ in range(output_size)
        ]
        self.biases = [0.0 for _ in range(output_size)]

        # Activation function
        if activation == "sigmoid":
            self.activate = sigmoid
            self.activate_derivative = sigmoid_derivative
        elif activation == "relu":
            self.activate = relu
            self.activate_derivative = relu_derivative
        elif activation == "tanh":
            self.activate = tanh_act
            self.activate_derivative = tanh_derivative
        else:
            self.activate = sigmoid
            self.activate_derivative = sigmoid_derivative

        # Cache for backprop
        self.input_cache = None
        self.z_cache = None
        self.output_cache = None
        self.dweights = None
        self.dbiases = None

    def forward(self, inputs):
        """Forward pass through this layer."""
        self.input_cache = inputs
        self.z_cache = []
        self.output_cache = []

        for i in range(self.output_size):
            z = self.biases[i]
            for j in range(self.input_size):
                z += self.weights[i][j] * inputs[j]
            self.z_cache.append(z)
            self.output_cache.append(self.activate(z))

        return self.output_cache[:]

    def backward(self, d_outputs, learning_rate):
        """Backward pass - compute gradients and update weights."""
        d_inputs = [0.0] * self.input_size

        for i in range(self.output_size):
            # Chain rule: d_loss/d_z = d_loss/d_output * d_output/d_z
            if self.activation_name == "relu":
                dz = d_outputs[i] * self.activate_derivative(self.z_cache[i])
            else:
                dz = d_outputs[i] * self.activate_derivative(self.output_cache[i])

            for j in range(self.input_size):
                d_inputs[j] += dz * self.weights[i][j]
                self.weights[i][j] -= learning_rate * dz * self.input_cache[j]
            self.biases[i] -= learning_rate * dz

        return d_inputs


class NeuralNetwork:
    """Feedforward Neural Network with backpropagation."""

    def __init__(self, layer_sizes, activation="sigmoid", learning_rate=0.5):
        """
        Args:
            layer_sizes: List like [2, 4, 1] (input, hidden..., output)
            activation: Activation function name ("sigmoid", "relu", "tanh")
            learning_rate: Learning rate for gradient descent
        """
        self.layers = []
        self.learning_rate = learning_rate
        self.loss_history = []

        for i in range(len(layer_sizes) - 1):
            # Use sigmoid for output layer, specified activation for hidden
            act = activation if i < len(layer_sizes) - 2 else "sigmoid"
            layer = DenseLayer(layer_sizes[i], layer_sizes[i + 1], act)
            self.layers.append(layer)

    def predict(self, inputs):
        """Forward pass through the entire network."""
        current = list(inputs)
        for layer in self.layers:
            current = layer.forward(current)
        return current

    def train(self, training_data, targets, epochs=1000, verbose=True):
        """Train the network using backpropagation.

        Args:
            training_data: List of input vectors
            targets: List of target output vectors
            epochs: Number of training iterations over all samples
            verbose: Print progress every 100 epochs

        Returns:
            List of average loss values per epoch
        """
        self.loss_history = []
        n = len(training_data)

        for epoch in range(1, epochs + 1):
            total_loss = 0.0

            for inputs, expected in zip(training_data, targets):
                # Forward pass
                output = self.predict(inputs)
                total_loss += mse_loss(output, expected)

                # Backward pass
                d_output = [0.0] * len(output)
                for i in range(len(output)):
                    d_output[i] = 2 * (output[i] - expected[i]) / len(output)

                # Propagate error backwards through layers
                error = d_output
                for layer in reversed(self.layers):
                    error = layer.backward(error, self.learning_rate)

            avg_loss = total_loss / n
            self.loss_history.append(avg_loss)

            if verbose and epoch % (max(1, epochs // 10)) == 0:
                bar_len = 30
                progress = min(bar_len, int(bar_len * epoch / epochs))
                bar = "#" * progress + "." * (bar_len - progress)
                print(f"  Epoch {epoch:>5}/{epochs} [{bar}] Loss: {avg_loss:.6f}")

        return self.loss_history

    def evaluate(self, test_data, test_targets, threshold=0.5):
        """Evaluate accuracy on test data."""
        correct = 0
        total = len(test_data)
        results = []

        for inputs, expected in zip(test_data, test_targets):
            output = self.predict(inputs)
            predicted = [1 if o >= threshold else 0 for o in output]
            is_correct = predicted == expected
            correct += int(is_correct)
            results.append({
                "input": inputs,
                "expected": expected,
                "predicted_raw": output,
                "predicted_binary": predicted,
                "correct": is_correct,
            })

        accuracy = (correct / total) * 100 if total > 0 else 0
        return {
            "accuracy": accuracy,
            "correct": correct,
            "total": total,
            "results": results,
        }

    def get_weights_summary(self):
        """Return a summary of all weights in the network."""
        summary = []
        for i, layer in enumerate(self.layers):
            total_params = layer.output_size * layer.input_size + layer.output_size
            w_sum = sum(abs(layer.weights[r][c]) for r in range(layer.output_size) for c in range(layer.input_size))
            avg_w = w_sum / (layer.output_size * layer.input_size) if total_params > 0 else 0
            summary.append({
                "layer": i + 1,
                "type": "hidden" if i < len(self.layers) - 1 else "output",
                "shape": f"{layer.input_size} -> {layer.output_size}",
                "activation": layer.activation_name,
                "total_params": total_params,
                "avg_abs_weight": round(avg_w, 6),
            })
        return summary


class ASCIIConfusionMatrix:
    """Draws a confusion matrix in ASCII for binary classification."""

    @staticmethod
    def render(tp, tn, fp, fn, labels=None):
        """Render a 2x2 confusion matrix.

        Args:
            tp, tn, fp, fn: True Positive, True Negative, False Positive, False Negative
            labels: Optional [positive_label, negative_label]

        Returns:
            List of strings forming the ASCII matrix
        """
        if labels is None:
            labels = ["Pos", "Neg"]
        pos, neg = labels

        total = tp + tn + fp + fn
        accuracy = (tp + tn) / total * 100 if total else 0
        precision = tp / (tp + fp) * 100 if (tp + fp) else 0
        recall = tp / (tp + fn) * 100 if (tp + fn) else 0
        f1 = 2 * precision * recall / (precision + recall) if (precision + recall) else 0

        rows = []
        w = 14
        rows.append(f"{'' :>20} | {'Predicted':^{w*2 + 1}}")
        rows.append(f"{'' :>20} | {'':>{w}} {pos:^{w}} {neg:^{w}}")
        rows.append(f"{'Actual' :>20}-+-{'-'*w}-+-{'-'*w}-+-{'-'*w}")
        rows.append(f"{pos :>20} | {tp:>{w}} | {fn:>{w}}")
        rows.append(f"{neg :>20} | {fp:>{w}} | {tn:>{w}}")
        rows.append(f"")
        rows.append(f"  Accuracy:  {accuracy:.1f}%  |  Precision: {precision:.1f}%")
        rows.append(f"  Recall:    {recall:.1f}%  |  F1-Score:  {f1:.1f}%")
        return rows


def xor_demo():
    """Train a neural network on the XOR problem - the classic NN test."""
    print("\n" + "=" * 50)
    print("  XOR PROBLEM - The classic neural network test")
    print("  A network with 2 hidden neurons CANNOT solve XOR,")
    print("  but 4+ hidden neurons can learn it easily!")
    print("=" * 50)

    training = [[0, 0], [0, 1], [1, 0], [1, 1]]
    targets = [[0], [1], [1], [0]]

    nn = NeuralNetwork([2, 4, 1], activation="sigmoid", learning_rate=2.0)
    nn.train(training, targets, epochs=2000, verbose=True)

    print("\n  Results:")
    print(f"  {'Input':>10} | {'Expected':>10} | {'Predicted':>10} | {'Rounded':>10}")
    print(f"  {'-'*10} | {'-'*10} | {'-'*10} | {'-'*10}")
    for inp, exp in zip(training, targets):
        out = nn.predict(inp)
        print(f"  {str(inp):>10} | {str(exp):>10} | {out[0]:>10.6f} | {round(out[0]):>10}")

    return nn


def logic_gates_demo():
    """Train and test AND, OR, NAND logic gates."""
    print("\n" + "=" * 50)
    print("  LOGIC GATES - AND, OR, NAND")
    print("=" * 50)

    inputs = [[0, 0], [0, 1], [1, 0], [1, 1]]
    gates = {
        "AND": [[0], [0], [0], [1]],
        "OR": [[0], [1], [1], [1]],
        "NAND": [[1], [1], [1], [0]],
    }

    for gate_name, targets in gates.items():
        print(f"\n  --- {gate_name} Gate ---")
        nn = NeuralNetwork([2, 3, 1], activation="sigmoid", learning_rate=1.5)
        nn.train(inputs, targets, epochs=1000, verbose=False)

        print(f"  {'A':>4} | {'B':>4} | {'Target':>8} | {'Output':>8}")
        print(f"  {'-'*4} | {'-'*4} | {'-'*8} | {'-'*8}")
        for inp, tgt in zip(inputs, targets):
            out = nn.predict(inp)
            print(f"  {inp[0]:>4} | {inp[1]:>4} | {tgt[0]:>8} | {out[0]:>8.4f}")


def pattern_classifier_demo():
    """Classify simple 3x3 pixel patterns into categories."""
    print("\n" + "=" * 50)
    print("  PATTERN CLASSIFIER - 3x3 Grid Recognition")
    print("  Network learns to identify: H-line, V-line, X, Diagonal")
    print("=" * 50)

    # Patterns encoded as 9-element binary vectors (3x3 grid, row by row)
    horizontal = [
        [0, 0, 0, 1, 1, 1, 0, 0, 0],  # middle row
        [1, 1, 1, 0, 0, 0, 0, 0, 0],  # top row
        [0, 0, 0, 0, 0, 0, 1, 1, 1],  # bottom row
    ]
    vertical = [
        [0, 1, 0, 0, 1, 0, 0, 1, 0],  # middle column
        [1, 0, 0, 1, 0, 0, 1, 0, 0],  # left column
        [0, 0, 1, 0, 0, 1, 0, 0, 1],  # right column
    ]
    x_shape = [
        [1, 0, 1, 0, 1, 0, 1, 0, 1],  # X pattern
        [1, 0, 1, 0, 1, 0, 1, 0, 1],  # duplicate for training
    ]
    diagonal = [
        [1, 0, 0, 0, 1, 0, 0, 0, 1],  # main diagonal
        [0, 0, 1, 0, 1, 0, 1, 0, 0],  # anti-diagonal
    ]

    # One-hot encoded targets: [H-line, V-line, X, Diagonal]
    training = horizontal + vertical + x_shape + diagonal
    targets = (
        [[1, 0, 0, 0]] * len(horizontal) +
        [[0, 1, 0, 0]] * len(vertical) +
        [[0, 0, 1, 0]] * len(x_shape) +
        [[0, 0, 0, 1]] * len(diagonal)
    )

    nn = NeuralNetwork([9, 12, 4], activation="sigmoid", learning_rate=1.0)
    nn.train(training, targets, epochs=3000, verbose=True)

    # Test
    print("\n  Classification Results:")
    labels = ["H-line", "V-line", "X", "Diagonal"]
    for inp, tgt in zip(training, targets):
        out = nn.predict(inp)
        # Render 3x3 grid
        grid_rows = []
        for r in range(3):
            row_str = " ".join("#" if inp[r * 3 + c] else "." for c in range(3))
            grid_rows.append(row_str)

        max_idx = out.index(max(out))
        expected_idx = tgt.index(1)
        status = "OK" if max_idx == expected_idx else "WRONG"

        print(f"\n  Pattern (predicted: {labels[max_idx]}, expected: {labels[expected_idx]}) [{status}]")
        for gr in grid_rows:
            print(f"    {gr}")
        print(f"    Raw output: {[round(o, 3) for o in out]}")


def loss_chart_demo(nn):
    """Display training loss as an ASCII chart."""
    print("\n" + "=" * 50)
    print("  TRAINING LOSS CURVE")
    print("=" * 50)

    if not nn.loss_history:
        print("  No loss history available.")
        return

    history = nn.loss_history
    width = 60
    height = 15

    max_loss = max(history)
    min_loss = min(history)
    loss_range = max_loss - min_loss if max_loss != min_loss else 1.0

    # Sample points to fit width
    n = len(history)
    step = max(1, n // width)
    sampled = history[::step][:width]

    canvas = [[" " for _ in range(len(sampled) + 6)] for _ in range(height)]

    for i, loss in enumerate(sampled):
        normalized = (loss - min_loss) / loss_range
        y = int((1 - normalized) * (height - 1))
        y = max(0, min(height - 1, y))
        canvas[y][i + 5] = "#"

    # Y-axis labels
    for row in range(height):
        val = max_loss - (row / (height - 1)) * loss_range if height > 1 else max_loss
        label = f"{val:.4f}"
        canvas[row][0:5] = list(label)

    print(f"  Epoch: 0 {' ' * (len(sampled) - 8)} Epoch: {n}")
    for row in canvas:
        print("  " + "".join(row))


def demo():
    """Run all neural network demonstrations."""
    print("=" * 60)
    print("  NEURAL NETWORK FROM SCRATCH")
    print("  Pure Python - No NumPy, No TensorFlow, No PyTorch!")
    print("=" * 60)
    print()
    print("  Architecture: Feedforward with backpropagation")
    print("  Features:")
    print("    - Custom activation functions (sigmoid, ReLU, tanh)")
    print("    - Xavier weight initialization")
    print("    - MSE & Cross-Entropy loss functions")
    print("    - ASCII confusion matrix & loss chart")
    print("    - Pattern classifier on 3x3 grids")
    print()

    # Demo 1: XOR
    nn = xor_demo()

    # Demo 2: Loss chart from XOR training
    loss_chart_demo(nn)

    # Demo 3: Logic gates
    logic_gates_demo()

    # Demo 4: Pattern classifier
    pattern_classifier_demo()

    # Demo 5: Network architecture summary
    print("\n" + "=" * 50)
    print("  NETWORK ARCHITECTURE SUMMARY")
    print("=" * 50)
    summary = nn.get_weights_summary()
    total_params = 0
    for layer in summary:
        total_params += layer["total_params"]
        print(f"  Layer {layer['layer']} ({layer['type']:>6}): {layer['shape']} | {layer['activation']} | Params: {layer['total_params']} | Avg |w|: {layer['avg_abs_weight']}")
    print(f"\n  Total trainable parameters: {total_params}")

    print("\n" + "=" * 60)
    print("  All demos completed successfully!")
    print("=" * 60)


if __name__ == "__main__":
    demo()
