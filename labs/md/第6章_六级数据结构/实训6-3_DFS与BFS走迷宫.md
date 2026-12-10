# 实训 6-3　DFS 与 BFS 走迷宫
> **适用对象**：14 岁左右初中生（GESP 一至八级备考，按级别递进）
> **课程性质**：青少年编程实训课（GESP 一至八级备考） · 实训课
> **建议课时**：1 课时（45 分钟）
> **技术栈**：Python 3.10+ · Thonny / IDLE / VS Code · Windows 10+ 或 macOS 12+
> **教学理念**：任务驱动，边做边学，做完能讲清
> **对应教程**：第 6 章 六级数据结构 · 项目任务 3（对应课件 U28 第 3 讲）
> **更新时间**：2026年12月10日
> **编撰人**：郑哲

---

## 一、实训目标

1. 能把迷宫画成 5×5 的 0／1 网格，说清 0 是路、1 是墙；
2. 能用 DFS 数出迷宫里有几个连通块；
3. 能用 BFS 求出左上角到右下角的最少步数；
4. 能根据距离表倒推出一条最短路线。

## 二、知识要点

| 概念 / 工具 | 要点说明 |
| --- | --- |
| 网格坐标 | 用 `(行, 列)` 找格子，左上角是 `(0, 0)`，右下角是 `(4, 4)`。 |
| 连通块 | 上下左右连成一片的路。隔开的孤岛各算一块。 |
| DFS | 深度优先，像走迷宫时"一条路走到黑，撞墙再回头"，常用栈或递归。 |
| BFS | 广度优先，像水波一层层扩散，第一次到达某格时步数一定最少。 |
| `deque` | 双端队列。BFS 从队首取格子、把新格子放到队尾。 |
| 距离表 | 记每格离起点几步，起点记 0，没走到记 -1。 |

> **小贴士**：这是 GESP 六级考点。DFS 管"有没有、有几块"，BFS 管"最少几步"，考试常放在一起考。

## 三、实训步骤

**第 1 步：画出迷宫网格**

新建 `maze.py`。0 是能走的路，1 是墙。用两层列表存，再按行打印出来看看。

```python
grid = [
    [0, 0, 0, 1, 0],
    [1, 1, 0, 1, 1],
    [0, 0, 0, 0, 0],
    [0, 1, 1, 1, 0],
    [0, 0, 0, 1, 0],
]
for row in grid:
    print(" ".join(str(x) for x in row))
```

看到什么：打印出 5 行 5 列的 0 和 1。右上角那个孤零零的 0 被墙围住了，等会儿会被 DFS 单独数成一块。

> **注意**：四个方向就是上下左右，斜着走不算。统一写成 `DIRS = [(1,0),(-1,0),(0,1),(0,-1)]`。

**第 2 步：用 DFS 数连通块**

从每个没访问过的 0 出发，用栈把它能摸到的 0 全标记掉。出发几次，就有几块。

```python
DIRS = [(1, 0), (-1, 0), (0, 1), (0, -1)]

def count_blocks(g):
    n = len(g)
    seen = [[False] * n for _ in range(n)]
    blocks = 0
    for i in range(n):
        for j in range(n):
            if g[i][j] == 0 and not seen[i][j]:
                blocks += 1
                stack = [(i, j)]
                seen[i][j] = True
                while stack:
                    x, y = stack.pop()
                    for dx, dy in DIRS:
                        nx, ny = x + dx, y + dy
                        if 0 <= nx < n and 0 <= ny < n and g[nx][ny] == 0 and not seen[nx][ny]:
                            seen[nx][ny] = True
                            stack.append((nx, ny))
    return blocks

print("连通块数量：", count_blocks(grid))
```

看到什么：`连通块数量： 2`。一大片是起点到终点的大路，另一片是右上角那个被围住的孤格。

**第 3 步：用 BFS 求最少步数**

起点距离记 0，每扩一层就加 1。第一次走到终点，得到的就是最少步数。

```python
from collections import deque

def shortest(g):
    n = len(g)
    dist = [[-1] * n for _ in range(n)]
    q = deque()
    if g[0][0] == 0:
        dist[0][0] = 0
        q.append((0, 0))
    while q:
        x, y = q.popleft()
        for dx, dy in DIRS:
            nx, ny = x + dx, y + dy
            if 0 <= nx < n and 0 <= ny < n and g[nx][ny] == 0 and dist[nx][ny] == -1:
                dist[nx][ny] = dist[x][y] + 1
                q.append((nx, ny))
    return dist[n - 1][n - 1]

print("最少步数：", shortest(grid))
```

看到什么：`最少步数： 8`。BFS 一层层推进，不会漏掉更短的走法。

**第 4 步：倒推出一条最短路线**

从终点出发，每次退回距离少 1 的邻居，一路退到起点。

```python
def one_path(g):
    n = len(g)
    dist = [[-1] * n for _ in range(n)]
    q = deque([(0, 0)])
    dist[0][0] = 0
    while q:
        x, y = q.popleft()
        for dx, dy in DIRS:
            nx, ny = x + dx, y + dy
            if 0 <= nx < n and 0 <= ny < n and g[nx][ny] == 0 and dist[nx][ny] == -1:
                dist[nx][ny] = dist[x][y] + 1
                q.append((nx, ny))
    path = [(n - 1, n - 1)]
    while path[-1] != (0, 0):
        x, y = path[-1]
        for dx, dy in DIRS:
            nx, ny = x + dx, y + dy
            if 0 <= nx < n and 0 <= ny < n and dist[nx][ny] == dist[x][y] - 1:
                path.append((nx, ny))
                break
    return path[::-1]

print("一条最短路线：", one_path(grid))
```

看到什么：`一条最短路线： [(0, 0), (0, 1), (0, 2), (1, 2), (2, 2), (2, 3), (2, 4), (3, 4), (4, 4)]`，一共 9 个格子、8 步。

## 四、动手练习

- 【必做】把 `grid[1][4]` 从 1 改成 0，重跑第 2、3 步，说说连通块和步数各变成多少。
- 【必做】把终点改成 `(4, 0)`，只改第 3 步返回的那一行，算出新的最少步数。
- 【选做】在 `count_blocks` 里加一个计数器，顺便统计最大那块有几个格子。
- 【选做】把 DFS 的栈换成递归函数，输出还是 `连通块数量： 2` 就算成功。

## 五、思考题

1. 为什么 BFS 第一次到达某格时的步数一定最少，DFS 却不一定？
2. visited（或 seen）数组如果不设，会发生什么？举一个"绕回原点"的例子。
3. 如果允许斜着走，四个方向要改成八个方向，`DIRS` 里该加哪几组数？

## 六、常见错误速查表

| 报错 / 现象 | 原因 | 解决方法 |
| --- | --- | --- |
| `IndexError` 越界 | 没判断行列范围就访问邻居 | 先写 `0 <= nx < n and 0 <= ny < n` |
| 程序停不下来 | 没标记已访问，来回打转 | 入队或入栈前就把 `seen` 设为 True |
| 连通块数偏多 | 把墙也算成了路 | 判断条件里写上 `g[nx][ny] == 0` |
| 步数比实际大 | 把 BFS 写成了 DFS | 用 `q.popleft()` 取队首，别用 `pop()` |
| 路线倒着印 | 从终点退回后没翻转 | 返回 `path[::-1]` |
