#!/usr/bin/env python3
"""
Neural Network from Scratch
A simple feedforward neural network implemented from scratch with NumPy.
Supports arbitrary layers, activation functions, training with backpropagation,
and ASCII visualization of network architecture and weights.
"""

import math
import random
from typing import List, Tuple, Optional, Callable


def sigmoid(x): return 1 / (1 + math.exp(-max(-500, min(500, x))))
def sigmoid_deriv(x): return x * (1 - x)
def relu(x): return max(0, x)
def relu_deriv(x): return 1 if x > 0 else 0

class NeuralNetwork:
    def __init__(self, layer_sizes: List[int], learning_rate=0.5):
        self.layers = layer_sizes
        self.lr = learning_rate
        self.weights = []
        self.biases = []
        self.activations = []
        for i in range(len(layer_sizes) - 1):
            w = [[random.uniform(-1, 1) for _ in range(layer_sizes[i])] for _ in range(layer_sizes[i+1])]
            b = [random.uniform(-0.5, 0.5) for _ in range(layer_sizes[i+1])]
            self.weights.append(w)
            self.biases.append(b)

    def forward(self, inputs: List[float]) -> List[float]:
        self.activations = [inputs[:]]
        current = inputs[:]
        for l in range(len(self.weights)):
            new = []
            for j in range(len(self.weights[l])):
                s = sum(self.weights[l][j][k] * current[k] for k in range(len(current))) + self.biases[l][j]
                new.append(sigmoid(s))
            self.activations.append(new)
            current = new
        return current

    def train(self, inputs, targets, epochs=1000):
        for ep in range(epochs):
            total_err = 0
            for x, y in zip(inputs, targets):
                out = self.forward(x)
                errors = [out[i] - y[i] for i in range(len(out))]
                total_err += sum(e**2 for e in errors)
                deltas = [errors[i] * sigmoid_deriv(out[i]) for i in range(len(out))]
                for l in range(len(self.weights)-1, -1, -1):
                    new_deltas = [0]*len(self.weights[l][0])
                    for j in range(len(self.weights[l])):
                        for k in range(len(self.weights[l][j])):
                            new_deltas[k] += self.weights[l][j][k] * deltas[j]
                            self.weights[l][j][k] -= self.lr * deltas[j] * self.activations[l][k]
                        self.biases[l][j] -= self.lr * deltas[j]
                    deltas = [d * sigmoid_deriv(self.activations[l][k]) for k, d in enumerate(new_deltas)]
            if (ep+1) % 200 == 0:
                print(f"  Epoch {ep+1:>5} | Error: {total_err:.6f}")

    def predict(self, inputs): return self.forward(inputs)

    def render_architecture(self) -> str:
        lines = []
        max_n = max(self.layers)
        for li, size in enumerate(self.layers):
            col = []
            for ni in range(max_n):
                if ni < size:
                    a = self.activations[li][ni] if li < len(self.activations) else 0
                    col.append(f"  O({a:.2f})")
                else:
                    col.append("      ")
            lines.append(col)
        out = []
        for row in range(max_n):
            line = "  ".join(lines[c][row] for c in range(len(self.layers)))
            out.append(line)
        w_lines = []
        for l in range(len(self.weights)):
            w_lines.append(f"  Layer {l}->{l+1}: {self.weights[l][0][0]:.4f}...{self.weights[l][-1][-1]:.4f}")
        return "\n".join(out) + "\n\n" + "\n".join(w_lines)

    def render_weights_heatmap(self) -> str:
        lines = []
        for l in range(len(self.weights)):
            lines.append(f"\n  Weights Layer {l} -> {l+1} ({len(self.weights[l])}x{len(self.weights[l][0]):}):")
            for row in self.weights[l]:
                line = "    "
                for v in row:
                    if v > 0.5: ch = '#'
                    elif v > 0: ch = '+'
                    elif v > -0.5: ch = '-'
                    else: ch = '.'
                    line += ch + ' '
                lines.append(line)
        return "\n".join(lines)


def demo():
    print("=" * 60)
    print("  NEURAL NETWORK FROM SCRATCH")
    print("=" * 60)

    random.seed(42)
    nn = NeuralNetwork([2, 4, 1], learning_rate=0.8)

    xor_data = [
        ([0, 0], [0]), ([0, 1], [1]),
        ([1, 0], [1]), ([1, 1], [0]),
    ]

    print("\n  Training XOR gate...")
    nn.train([x for x, y in xor_data], [y for x, y in xor_data], epochs=2000)

    print("\n  Predictions:")
    for x, y in xor_data:
        pred = nn.predict(x)[0]
        print(f"    {x} -> {pred:.4f} (expected {y[0]})")

    print("\n  Architecture:")
    print(nn.render_architecture())
    print("\n  Weight Heatmap:")
    print(nn.render_weights_heatmap())


if __name__ == "__main__":
    demo()
