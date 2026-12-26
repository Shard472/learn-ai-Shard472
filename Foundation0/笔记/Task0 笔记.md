# Foundation 0 代码笔记

## 输入和输出

input() 读入一行，返回字符串。读取两个用空白隔开的整数时，先调用 split()，再用 int 转换每一项。

~~~python
a, b = map(int, input().split())
print(a + b)
~~~

sep 决定多个值之间的分隔符，end 决定末尾加什么。默认的 end 是换行符 \n。

~~~python
print(2, 3, sep="+", end="=")
print(5)  # 两次输出合起来是 2+3=5
~~~

## 列表

下标从 0 开始。下面各段分别给出初始列表，方便单独运行。

### 添加元素和修改元素

~~~python
nums = [1, 2]
nums.append(3)       # 末尾加入一个值
nums.insert(1, 9)    # 在下标 1 前插入，原元素向后移动
nums.extend([4, 5])  # 逐个加入多个值
nums[1] = 8          # 替换下标 1 的值
print(nums)          # [1, 8, 2, 3, 4, 5]
~~~

### 查找与删除

~~~python
nums = [1, 2, 1, 3]
print(1 in nums, "1" in nums)  # True False
print(nums.index(1), nums.count(1))  # 0 2
nums.remove(1)   # 按值删除第一个 1
last = nums.pop()  # 移除并返回最后一个值
del nums[0]      # 按下标删除
print(nums, last)  # [1] 3
nums.clear()
print(nums)      # []
~~~

### 排序、反转和切片

~~~python
nums = [3, 1, 2]
nums.sort()
print(nums)  # [1, 2, 3]
nums.sort(reverse=True)
print(nums)  # [3, 2, 1]
nums.reverse()
print(nums)  # [1, 2, 3]
print(nums[0:2:1])  # [1, 2]
print(nums[::-1])   # [3, 2, 1]
~~~

切片写作 nums[start:stop:step]，包含起点，不包含终点。reverse() 原地修改列表，切片会产生新列表。

## 循环与边界

~~~python
for i in range(1, 4):
    print(i)  # 依次输出 1、2、3
~~~

遍历闭区间时，range 的终点要多加 1。题目中的编号从 1 开始时，编号 u 对应下标 u - 1。
