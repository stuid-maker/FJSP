"""
FJSP 编码/解码/邻域操作模块

采用经典的双向量编码：
  - MA (Machine Assignment) 向量：每道工序分配的机器编号
  - OS (Operation Sequence) 向量：工序排列，用工件编号重复出现的次序表示该工件的第几道工序

提供解码算法（贪心左移）和三种邻域操作。
"""

import random
import copy
from fjsp_data import FJSPInstance


class Solution:
    """FJSP 解的表示

    Attributes:
        ma: 机器分配向量，ma[k] 为第 k 道工序（按工件顺序展平）选择的机器
        os: 工序排列向量，元素为工件编号，同一工件第 k 次出现对应其第 k 道工序
    """

    def __init__(self, ma, os_seq):
        self.ma = list(ma)
        self.os = list(os_seq)

    def copy(self):
        return Solution(self.ma[:], self.os[:])


def build_op_index(instance):
    """构建工序的全局索引映射

    将所有工序按 (job_id, op_id) 顺序展平编号，
    返回双向映射便于 MA 向量与 (job, op) 之间的转换。

    Returns:
        flat_to_pair: list of (job_id, op_id)，按全局索引排列
        pair_to_flat: dict {(job_id, op_id): flat_index}
    """
    flat_to_pair = []
    pair_to_flat = {}
    idx = 0
    for i, job in enumerate(instance.jobs):
        for j in range(len(job)):
            flat_to_pair.append((i, j))
            pair_to_flat[(i, j)] = idx
            idx += 1
    return flat_to_pair, pair_to_flat


# --------------- 初始解生成 ---------------

def generate_initial_solution(instance, flat_to_pair, pair_to_flat, greedy_ratio=0.3):
    """生成初始解

    Args:
        instance: FJSP 实例
        flat_to_pair: 全局索引 -> (job, op) 映射
        pair_to_flat: (job, op) -> 全局索引映射
        greedy_ratio: 贪心选择最短加工时间机器的概率

    Returns:
        Solution 对象
    """
    total_ops = instance.total_operations

    # 生成 MA 向量：对每道工序选择一台机器
    ma = [0] * total_ops
    for k in range(total_ops):
        job_id, op_id = flat_to_pair[k]
        options = instance.jobs[job_id][op_id]
        if random.random() < greedy_ratio:
            # 贪心：选加工时间最短的机器
            best = min(options, key=lambda x: x[1])
            ma[k] = best[0]
        else:
            # 随机选择
            ma[k] = random.choice(options)[0]

    # 生成 OS 向量：每个工件编号出现 n_ops 次，随机打乱
    os_seq = []
    for i, job in enumerate(instance.jobs):
        os_seq.extend([i] * len(job))
    random.shuffle(os_seq)

    return Solution(ma, os_seq)


# --------------- 解码：将编码转化为调度方案 ---------------

def decode(solution, instance, flat_to_pair, pair_to_flat):
    """解码求 makespan 并返回详细调度方案

    按 OS 向量顺序依次安排每道工序，采用贪心左移策略：
    每道工序的开始时间 = max(工件前序完成时间, 机器空闲时间)。

    Returns:
        makespan: 最大完工时间
        schedule: list of (job_id, op_id, machine_id, start_time, end_time)
    """
    n_jobs = instance.n_jobs

    # 记录每个工件当前已调度的工序数
    job_op_count = [0] * n_jobs
    # 每个工件最后一道工序的完成时间
    job_end_time = [0] * n_jobs
    # 每台机器最后一道工序的完成时间
    machine_end_time = [0] * instance.n_machines

    schedule = []

    for gene in solution.os:
        job_id = gene
        op_id = job_op_count[job_id]
        flat_idx = pair_to_flat[(job_id, op_id)]
        machine_id = solution.ma[flat_idx]

        proc_time = instance.get_processing_time(job_id, op_id, machine_id)

        # 最早可开始时间
        start = max(job_end_time[job_id], machine_end_time[machine_id])
        end = start + proc_time

        job_end_time[job_id] = end
        machine_end_time[machine_id] = end
        job_op_count[job_id] += 1

        schedule.append((job_id, op_id, machine_id, start, end))

    makespan = max(job_end_time)
    return makespan, schedule


def calc_makespan(solution, instance, flat_to_pair, pair_to_flat):
    """仅计算 makespan（不保存完整调度，速度更快）"""
    n_jobs = instance.n_jobs
    job_op_count = [0] * n_jobs
    job_end_time = [0] * n_jobs
    machine_end_time = [0] * instance.n_machines

    for gene in solution.os:
        job_id = gene
        op_id = job_op_count[job_id]
        flat_idx = pair_to_flat[(job_id, op_id)]
        machine_id = solution.ma[flat_idx]

        proc_time = instance.get_processing_time(job_id, op_id, machine_id)
        start = max(job_end_time[job_id], machine_end_time[machine_id])
        end = start + proc_time

        job_end_time[job_id] = end
        machine_end_time[machine_id] = end
        job_op_count[job_id] += 1

    return max(job_end_time)


# --------------- 邻域操作 ---------------

def neighbor_machine_reassign(solution, instance, flat_to_pair):
    """邻域操作1：机器变更

    随机选一道工序（有多于一台可选机器的），将其改为另一台可选机器。
    """
    new_sol = solution.copy()
    total_ops = len(new_sol.ma)

    # 筛选出有多台可选机器的工序
    candidates = []
    for k in range(total_ops):
        job_id, op_id = flat_to_pair[k]
        if len(instance.jobs[job_id][op_id]) > 1:
            candidates.append(k)

    if not candidates:
        return new_sol

    k = random.choice(candidates)
    job_id, op_id = flat_to_pair[k]
    current_machine = new_sol.ma[k]
    available = [m for m, _ in instance.jobs[job_id][op_id] if m != current_machine]
    new_sol.ma[k] = random.choice(available)
    return new_sol


def neighbor_swap(solution):
    """邻域操作2：工序交换

    在 OS 向量中随机交换两个属于不同工件的元素。
    """
    new_sol = solution.copy()
    os = new_sol.os
    n = len(os)

    # 随机选两个位置，要求属于不同工件
    max_attempts = 50
    for _ in range(max_attempts):
        i, j = random.sample(range(n), 2)
        if os[i] != os[j]:
            os[i], os[j] = os[j], os[i]
            return new_sol

    return new_sol


def neighbor_insert(solution):
    """邻域操作3：工序插入

    在 OS 向量中随机取一个元素，插入到另一个随机位置。
    """
    new_sol = solution.copy()
    os = new_sol.os
    n = len(os)

    i = random.randint(0, n - 1)
    j = random.randint(0, n - 2)
    gene = os.pop(i)
    os.insert(j, gene)
    return new_sol


def get_neighbor(solution, instance, flat_to_pair, weights=(0.4, 0.3, 0.3)):
    """根据权重随机选择一种邻域操作生成新解

    Args:
        weights: (机器变更, 交换, 插入) 的概率权重
    """
    r = random.random()
    if r < weights[0]:
        return neighbor_machine_reassign(solution, instance, flat_to_pair)
    elif r < weights[0] + weights[1]:
        return neighbor_swap(solution)
    else:
        return neighbor_insert(solution)
