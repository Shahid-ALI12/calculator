#!/usr/bin/env python3
"""
Binary Search Tree Visualizer
BST with insert, delete, search, traversals, and ASCII tree rendering.
Includes tree statistics, balancing check, and path finding.
"""

import random
from typing import Optional, List, Tuple, Generator


class TreeNode:
    """A node in the binary search tree."""
    def __init__(self, val: int):
        self.val = val
        self.left: Optional['TreeNode'] = None
        self.right: Optional['TreeNode'] = None
    def __repr__(self):
        return str(self.val)


class BST:
    """Binary Search Tree with full operations and ASCII visualization."""

    def __init__(self):
        self.root: Optional[TreeNode] = None
        self._size = 0

    def insert(self, val: int) -> bool:
        """Insert a value. Returns True if inserted, False if duplicate."""
        if self.root is None:
            self.root = TreeNode(val)
            self._size += 1
            return True
        return self._insert(self.root, val)

    def _insert(self, node: TreeNode, val: int) -> bool:
        if val == node.val:
            return False
        elif val < node.val:
            if node.left is None:
                node.left = TreeNode(val)
                self._size += 1
                return True
            return self._insert(node.left, val)
        else:
            if node.right is None:
                node.right = TreeNode(val)
                self._size += 1
                return True
            return self._insert(node.right, val)

    def search(self, val: int) -> Tuple[bool, List[int]]:
        """Search for a value. Returns (found, path of visited nodes)."""
        path = []
        node = self.root
        while node:
            path.append(node.val)
            if val == node.val:
                return True, path
            elif val < node.val:
                node = node.left
            else:
                node = node.right
        return False, path

    def delete(self, val: int) -> bool:
        """Delete a value. Returns True if deleted."""
 self.root, deleted = self._delete(self.root, val)
        if deleted:
            self._size -= 1
        return deleted

    def _delete(self, node: Optional[TreeNode], val: int) -> Tuple[Optional[TreeNode], bool]:
        if node is None:
            return None, False
        if val < node.val:
            node.left, deleted = self._delete(node.left, val)
            return node, deleted
        elif val > node.val:
            node.right, deleted = self._delete(node.right, val)
            return node, deleted
        else:
            if node.left is None:
                return node.right, True
            elif node.right is None:
                return node.left, True
            successor = self._min_node(node.right)
            node.val = successor.val
            node.right, _ = self._delete(node.right, successor.val)
            return node, True

    def _min_node(self, node: TreeNode) -> TreeNode:
        while node.left:
            node = node.left
        return node

    def inorder(self) -> List[int]:
        result = []
        self._inorder(self.root, result)
        return result

    def _inorder(self, node, result):
        if node:
            self._inorder(node.left, result)
            result.append(node.val)
            self._inorder(node.right, result)

    def preorder(self) -> List[int]:
        result = []
        self._preorder(self.root, result)
        return result

    def _preorder(self, node, result):
        if node:
            result.append(node.val)
            self._preorder(node.left, result)
            self._preorder(node.right, result)

    def postorder(self) -> List[int]:
        result = []
        self._postorder(self.root, result)
        return result

    def _postorder(self, node, result):
        if node:
            self._postorder(node.left, result)
            self._postorder(node.right, result)
            result.append(node.val)

    def level_order(self) -> List[List[int]]:
        if not self.root:
            return []
        result = []
        from collections import deque
        q = deque([self.root])
        while q:
            level = []
            for _ in range(len(q)):
                node = q.popleft()
                level.append(node.val)
                if node.left: q.append(node.left)
                if node.right: q.append(node.right)
            result.append(level)
        return result

    def height(self) -> int:
        return self._height(self.root)

    def _height(self, node) -> int:
        if not node:
            return 0
        return 1 + max(self._height(node.left), self._height(node.right))

    def is_balanced(self) -> bool:
        return self._is_balanced(self.root)[0]

    def _is_balanced(self, node) -> Tuple[bool, int]:
        if not node:
            return True, 0
        lb, lh = self._is_balanced(node.left)
        rb, rh = self._is_balanced(node.right)
        balanced = lb and rb and abs(lh - rh) <= 1
        return balanced, 1 + max(lh, rh)

    def min_val(self) -> Optional[int]:
        if not self.root: return None
        return self._min_node(self.root).val

    def max_val(self) -> Optional[int]:
        if not self.root: return None
        node = self.root
        while node.right:
            node = node.right
        return node.val

    def kth_smallest(self, k: int) -> Optional[int]:
        result = self.inorder()
        return result[k-1] if 1 <= k <= len(result) else None

    @property
    def size(self) -> int:
        return self._size

    def find_path(self, val: int) -> List[int]:
        """Find path from root to a value."""
        found, path = self.search(val)
        return path if found else []

    def render_ascii(self) -> str:
        """Render the BST as an ASCII tree."""
        if not self.root:
            return "  (empty tree)"

        lines, _, _, _ = self._render_node(self.root, 0, 0, "")
        return "\n".join("  " + line for line in lines if line.strip())

    def _render_node(self, node, x, y, prefix):
        if not node:
            return [], x, y, prefix
        label = str(node.val)
        my_lines = [f"{prefix}{label}"]
        my_x = x
        my_y = y
        right_lines, rx, ry, rpf = self._render_node(node.right, x + len(label) + 2, y, "")
        left_lines, lx, ly, lpf = self._render_node(node.left, x, y, "")
        if right_lines:
            conn = "  " + "|" * 0
            my_lines[0] += " ── " + right_lines[0]
            for rl in right_lines[1:]:
                my_lines.append("  " + len(my_lines[0]) * " "[:len(label)+4] + "  " + rl)
        if left_lines:
            my_lines.append("" + "|/")
            for ll in left_lines:
                my_lines.append("  " + ll)
        return my_lines, my_x, my_y, prefix

    def render(self) -> str:
        """Beautiful ASCII tree display using level-order traversal."""
        if not self.root:
            return "  (empty tree)"

        levels = self.level_order()
        max_w = len(str(max(v for level in levels for v in level))) + 2
        lines = []
        total = len(levels)

        for i, level in enumerate(levels):
            if not level:
                continue
            spacing = "  " * (total - i)
            node_str = spacing + (f"{'':>{max_w//2}}").join(f"{v:^{max_w}}" for v in level)
            lines.append(f"  {node_str}")
            if i < total - 1:
                edge = spacing + " " * (max_w // 2)
                for j in range(len(level)):
                    has_l = j < len(levels[i+1]) - len([x for x in levels[i] for _ in []]) if i+1 < len(levels) else False
                edge_line = []
                for j in range(len(level)):
                    left_child = 2*j
                    right_child = 2*j + 1
                    has_left = (i + 1 < len(levels) and left_child < len(levels[i + 1]))
                    has_right = (i + 1 < len(levels) and right_child < len(levels[i + 1]))
                    if has_left:
                        edge_line.append("/" + " " * (max_w - 2) + "\\" if has_right else "/" + " " * (max_w - 1))
                    elif has_right:
                        edge_line.append(" " * (max_w - 1) + "\\")
                    else:
                        edge_line.append(" " * max_w)
                lines.append("  " + spacing + "".join(edge_line))

        return "\n".join(lines)


def demo():
    print("=" * 60)
    print("  BINARY SEARCH TREE VISUALIZER")
    print("=" * 60)

    bst = BST()
    values = [50, 30, 70, 20, 40, 60, 80, 10, 25, 35, 45]
    for v in values:
        bst.insert(v)

    print(f"\n  Inserted: {values}")
    print(f"  Size: {bst.size}")
    print(f"  Height: {bst.height()}")
    print(f"  Balanced: {bst.is_balanced()}")
    print(f"  Min: {bst.min_val()}, Max: {bst.max_val()}")

    print(f"\n--- Tree Structure ---")
    print(bst.render())

    print(f"\n--- Traversals ---")
    print(f"  Inorder:   {bst.inorder()}")
    print(f"  Preorder:  {bst.preorder()}")
    print(f"  Postorder: {bst.postorder()}")
    print(f"  Level:     {bst.level_order()}")

    print(f"\n--- Search ---")
    for v in [40, 99]:
        found, path = bst.search(v)
        print(f"  Search {v}: {'Found' if found else 'Not found'} | Path: {path}")

    print(f"\n--- Kth Smallest ---")
    for k in [1, 5, 11]:
        print(f"  {k}st/nd/rd smallest: {bst.kth_smallest(k)}")

    print(f"\n--- Delete 30 ---")
    bst.delete(30)
    print(f"  Inorder after delete: {bst.inorder()}")
    print(f"  Size: {bst.size}")

    print(f"\n--- Random BST (10 values) ---")
    bst2 = BST()
    for v in random.sample(range(1, 100), 10):
        bst2.insert(v)
    print(f"  Values: {bst2.inorder()}")
    print(bst2.render())


if __name__ == "__main__":
    demo()
