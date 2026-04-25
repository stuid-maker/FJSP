"""
模拟退火(Simulated Annealing)求解器

实现了完整的 SA 流程：预热确定初温、几何降温、Metropolis 接受准则、
全局最优记录以及收敛历史追踪。
"""

import math
import random
import time

from fjsp_data import FJSPInstance
from schedule import (
    Solution, build_op_index, generate_initial_solution,
    calc_makespan, get_neighbor
)


class SAResult:
    """模拟退火运行结果

    Attributes:
        best_solution: 全局最优解
        best_makespan: 最优 makespan
        history: 每个温度步的 (迭代编号, 当前最优makespan) 列表，用于绘制收敛曲线
        elapsed_time: 总运行时间（秒）
        total_iterations: 总迭代次数
    """
    def __init__(self):
        self.best_solution = None
        self.best_makespan = float('inf')
        self.history = []
        self.elapsed_time = 0.0
        self.total_iterations = 0


def estimate_initial_temperature(
    instance, flat_to_pair, pair_to_flat, n_samples=200, accept_ratio=0.8
):
    """通过预热阶段估算初始温度

    生成多组随机邻域解，统计平均目标值恶化量 delta_avg，
    令 T0 = -delta_avg / ln(accept_ratio)，使初始接受率接近 accept_ratio。
    """
    deltas = []
    sol = generate_initial_solution(instance, flat_to_pair, pair_to_flat, greedy_ratio=0.3)
    base_cost = calc_makespan(sol, instance, flat_to_pair, pair_to_flat)

    for _ in range(n_samples):
        new_sol = get_neighbor(sol, instance, flat_to_pair)
        new_cost = calc_makespan(new_sol, instance, flat_to_pair, pair_to_flat)
        delta = new_cost - base_cost
        if delta > 0:
            deltas.append(delta)

    if not deltas:
        return 100.0

    delta_avg = sum(deltas) / len(deltas)
    t0 = -delta_avg / math.log(accept_ratio)
    return max(t0, 1.0)


def simulated_annealing(
    instance,
    t0=None,
    t_min=1e-3,
    alpha=0.97,
    markov_length=300,
    max_no_improve=60,
    neighbor_weights=(0.4, 0.3, 0.3),
    greedy_ratio=0.3,
    seed=None,
    verbose=True,
):
    """模拟退火主函数

    Args:
        instance: FJSPInstance 实例
        t0: 初始温度，None 则自动估算
        t_min: 终止温度
        alpha: 降温系数 (0 < alpha < 1)
        markov_length: 每个温度步的迭代次数（Markov 链长度）
        max_no_improve: 连续无改善的温度步数上限，超过则提前终止
        neighbor_weights: 三种邻域操作的概率权重
        greedy_ratio: 初始解中贪心选机器的比例
        seed: 随机种子，None 表示不固定
        verbose: 是否打印过程信息

    Returns:
        SAResult 对象
    """
    if seed is not None:
        random.seed(seed)

    flat_to_pair, pair_to_flat = build_op_index(instance)

    # 估算或使用指定的初始温度
    if t0 is None:
        t0 = estimate_initial_temperature(instance, flat_to_pair, pair_to_flat)
        if verbose:
            print(f"  自动估算初始温度: T0 = {t0:.2f}")

    # 生成初始解
    current_sol = generate_initial_solution(
        instance, flat_to_pair, pair_to_flat, greedy_ratio
    )
    current_cost = calc_makespan(current_sol, instance, flat_to_pair, pair_to_flat)

    best_sol = current_sol.copy()
    best_cost = current_cost

    result = SAResult()
    result.history.append((0, best_cost))

    t = t0
    total_iter = 0
    no_improve_count = 0
    start_time = time.time()

    if verbose:
        print(f"  初始 makespan: {current_cost}")
        print(f"  开始退火 (T0={t0:.2f}, alpha={alpha}, Markov={markov_length})")
        print()

    temp_step = 0
    while t > t_min and no_improve_count < max_no_improve:
        improved_this_step = False

        for _ in range(markov_length):
            total_iter += 1
            new_sol = get_neighbor(
                current_sol, instance, flat_to_pair, neighbor_weights
            )
            new_cost = calc_makespan(new_sol, instance, flat_to_pair, pair_to_flat)
            delta = new_cost - current_cost

            # Metropolis 接受准则
            if delta <= 0:
                current_sol = new_sol
                current_cost = new_cost
            else:
                prob = math.exp(-delta / t)
                if random.random() < prob:
                    current_sol = new_sol
                    current_cost = new_cost

            # 更新全局最优
            if current_cost < best_cost:
                best_sol = current_sol.copy()
                best_cost = current_cost
                improved_this_step = True

        if improved_this_step:
            no_improve_count = 0
        else:
            no_improve_count += 1

        temp_step += 1
        result.history.append((total_iter, best_cost))

        if verbose and temp_step % 20 == 0:
            elapsed = time.time() - start_time
            print(
                f"  Step {temp_step:4d} | T={t:8.3f} | "
                f"Best={best_cost:5d} | Current={current_cost:5d} | "
                f"NoImprove={no_improve_count:3d} | Time={elapsed:.1f}s"
            )

        # 几何降温
        t *= alpha

    elapsed = time.time() - start_time

    result.best_solution = best_sol
    result.best_makespan = best_cost
    result.elapsed_time = elapsed
    result.total_iterations = total_iter

    if verbose:
        print()
        print(f"  退火结束: 共 {temp_step} 温度步, {total_iter} 次迭代")
        print(f"  最优 makespan: {best_cost}")
        print(f"  运行时间: {elapsed:.2f}s")

    return result


def multi_start_sa(instance, n_runs=5, **sa_kwargs):
    """多次独立运行 SA 并返回最优结果

    Args:
        instance: FJSP 实例
        n_runs: 运行次数
        **sa_kwargs: 传递给 simulated_annealing 的其余参数

    Returns:
        best_result: 多次运行中最优的 SAResult
        all_results: 所有运行的 SAResult 列表
    """
    all_results = []
    best_result = None
    verbose = sa_kwargs.get('verbose', True)

    for run in range(n_runs):
        if verbose:
            print(f"{'='*50}")
            print(f"Run {run + 1}/{n_runs}")
            print(f"{'='*50}")

        result = simulated_annealing(instance, **sa_kwargs)
        all_results.append(result)

        if best_result is None or result.best_makespan < best_result.best_makespan:
            best_result = result

        if verbose:
            print()

    if verbose:
        makespans = [r.best_makespan for r in all_results]
        print(f"{'='*50}")
        print(f"多次运行汇总:")
        print(f"  最优: {min(makespans)}")
        print(f"  最差: {max(makespans)}")
        print(f"  平均: {sum(makespans)/len(makespans):.1f}")
        if instance.optimal_makespan:
            gap = (best_result.best_makespan - instance.optimal_makespan) / instance.optimal_makespan * 100
            print(f"  与最优解差距: {gap:.2f}%")

    return best_result, all_results
