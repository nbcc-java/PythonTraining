# 实训 1-5　循环与 turtle：画一面螺旋彩虹

> **适用对象**：14 岁左右初中生（GESP 一至八级备考，按级别递进）
> **课程性质**：青少年编程实训课（GESP 一至八级备考） · 实训课
> **建议课时**：1 课时（45 分钟）
> **技术栈**：Python 3.10+ · Thonny / IDLE / VS Code · Windows 10+ 或 macOS 12+
> **教学理念**：任务驱动，边做边学，做完能讲清
> **对应教程**：第 1 章 一级入门 · 项目任务 5（对应课件 U05 第 5 讲）
> **更新时间**：2026年12月10日
> **编撰人**：郑哲

---

## 一、实训目标

1. 能用 `for i in range(n)` 让一段代码重复执行指定次数；
2. 能用 `while True` 加 `break` 在合适的时候停下循环；
3. 能用 turtle 的 `forward`、`left`、`pencolor`、`pensize`、`circle`、`done` 画出图形；
4. 能用循环改颜色、改步长，画出一面渐变色螺旋彩虹。

## 二、知识要点

| 概念 / 工具 | 要点说明 |
| --- | --- |
| 循环 | 让同一段代码重复跑。就像体育老师喊"重复 10 次深蹲"，你不用喊 10 遍。 |
| `for i in range(n)` | `range(n)` 给出 0 到 n-1 这 n 个数，循环就跑 n 次。变量 `i` 每次自动变。 |
| `while` / `break` | `while` 只要条件成立就一直跑；`break` 是"紧急刹车"，立刻跳出循环。 |
| turtle | Python 自带的画图工具。先 `import turtle`，再创建一支"笔" `pen = turtle.Turtle()`。 |
| 常用画笔命令 | `forward(x)` 前进 x 步，`left(d)` 左转 d 度，`circle(r)` 画半径 r 的圆，`pensize(n)` 设笔粗，`pencolor(c)` 换颜色，`done()` 保持窗口。 |

> **小贴士**：这是 GESP 一级常考的循环应用。记住外角公式——画正 n 边形，每次转 `360 / n` 度，比如正方形转 90 度。

## 三、实训步骤

**第 1 步：让代码重复五次**

先不画图，认识循环。新建文件保存为 `rainbow.py`，输入：

```python
for i in range(5):
    print("第", i + 1, "次：向前走")
```

看到什么：屏幕上依次出现 `第 1 次：向前走` 到 `第 5 次：向前走`，一共 5 行。`range(5)` 让循环跑 5 次，`i` 从 0 数到 4。

> **注意**：循环体必须缩进 4 个空格，否则 Python 不知道哪些代码要重复。

**第 2 步：用 while 和 break 控制次数**

有时不知道要跑几次，就用 `while` 配 `break`：

```python
n = 0
while True:
    n += 1
    print("当前步数：", n)
    if n >= 3:
        break
print("循环结束，一共走了", n, "步")
```

看到什么：先打印 `当前步数： 1`、`2`、`3`，接着 `循环结束，一共走了 3 步`。`break` 一执行，循环立刻停下。

**第 3 步：让小海龟画一个正方形**

现在正式画图。运行下面代码，会弹出一个绘图窗口：

```python
import turtle
pen = turtle.Turtle()
for i in range(4):
    pen.forward(100)
    pen.left(90)
turtle.done()
```

看到什么：小海龟向前走 100 步、左转 90 度，重复 4 次，画出边长 100 的正方形。调用顺序是 `forward(100)`、`left(90)` 交替 4 回，最后 `done()` 让窗口留着不关。

> **注意**：`import turtle` 要写在最前面；`done()` 必须放最后，不然一闪而过看不到图。

**第 4 步：给画笔换粗、换色、画圆**

试试另外三个命令：

```python
import turtle
pen = turtle.Turtle()
pen.pensize(4)
pen.pencolor("skyblue")
pen.circle(60)
turtle.done()
```

看到什么：一笔粗细为 4 的天蓝色圆，半径 60。调用顺序是 `pensize(4)` → `pencolor("skyblue")` → `circle(60)` → `done()`。

**第 5 步：画出渐变色螺旋彩虹**

把循环和画笔合起来：每次换一种颜色，步长一点点变长，左转固定角度。

```python
import turtle
pen = turtle.Turtle()
pen.pensize(2)
colors = ["red", "orange", "yellow", "green", "blue", "purple"]
for i in range(90):
    pen.pencolor(colors[i % 6])
    pen.forward(4 + i * 0.6)
    pen.left(22)
turtle.done()
```

看到什么：画笔先设成 2 号粗细，然后循环 90 次。颜色按红、橙、黄、绿、蓝、紫轮流换（`% 6` 保证下标不越界），步长从 4 慢慢长到 57.4，每次左转 22 度，最后 `done()` 停住窗口。一幅越转越大的六色螺旋彩虹就出现了。

> **注意**：`4 + i * 0.6` 会算出小数，turtle 能直接接受；步长别设太大，否则一下就画到窗口外面去了。

## 四、动手练习

- 【必做】把第 3 步的正方形改成正三角形，提示：循环 3 次，每次转 `360 / 3` 度。
- 【必做】在第 5 步里把 `pen.left(22)` 改成 `pen.left(30)`，运行后说说螺旋变紧了还是变松了。
- 【选做】给彩虹加一行 `pen.pensize(1 + i % 5)`，让线条粗细也跟着变。
- 【选做】把颜色列表换成你喜欢的六种颜色，画一条属于你的彩虹。

## 五、思考题

1. `range(6)` 会产生哪些数？如果循环体里用 `i` 当步长，第一次和最后一次分别是多少？
2. `break` 和循环条件自然结束有什么区别？第 2 步如果删掉 `break` 会发生什么？
3. 画正 n 边形时为什么每次转 `360 / n` 度？画正五边形应该转多少度？

## 六、常见错误速查表

| 报错 / 现象 | 原因 | 解决方法 |
| --- | --- | --- |
| `NameError: name 'turtle' is not defined` | 忘了导入模块 | 在文件开头写 `import turtle` |
| `AttributeError: ... 'Turtle' object has no attribute 'pencolor'` | 方法名拼错，如 `pen.color` | 正确写法是 `pen.pencolor("red")` |
| 窗口一闪就没了 | 漏写 `turtle.done()` | 在代码最后加 `turtle.done()` |
| 图形画到窗口外面 | 步长太大或转向角度太小 | 减小 `forward()` 的数值，增大 `left()` 的角度 |
| `IndentationError` | 循环体没缩进 | 循环体内的语句统一缩进 4 个空格 |
