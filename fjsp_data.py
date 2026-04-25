"""
柔性作业车间调度问题(FJSP)数据定义模块

定义问题的数据结构，并提供 Instance 0 测试用例。
每道工序用 (机器编号, 加工时间) 的列表表示其可选加工方案。
"""

from dataclasses import dataclass, field


@dataclass
class FJSPInstance:
    """FJSP 问题实例

    Attributes:
        name: 实例名称
        n_jobs: 工件数量
        n_machines: 机器数量
        jobs: 三层嵌套列表 jobs[i][j] = [(machine_id, processing_time), ...]
              表示工件i的第j道工序在各可选机器上的加工时间
        optimal_makespan: 已知最优解（用于对比评估），None 表示未知
    """
    name: str
    n_jobs: int
    n_machines: int
    jobs: list = field(default_factory=list)
    optimal_makespan: int = None

    @property
    def total_operations(self):
        """所有工件的工序总数"""
        return sum(len(job) for job in self.jobs)

    def get_op_machines(self, job_id, op_id):
        """获取指定工序的可选机器列表"""
        return [m for m, _ in self.jobs[job_id][op_id]]

    def get_processing_time(self, job_id, op_id, machine_id):
        """获取指定工序在指定机器上的加工时间"""
        for m, t in self.jobs[job_id][op_id]:
            if m == machine_id:
                return t
        raise ValueError(
            f"Machine {machine_id} is not available for Job {job_id} Op {op_id}"
        )


def load_instance0():
    """加载 Instance 0 测试用例

    5 个工件，6 台机器 (M0-M5)，最优 makespan = 468。
    数据来源：课程大作业 PPT。
    """
    instance = FJSPInstance(
        name="Instance 0",
        n_jobs=5,
        n_machines=6,
        optimal_makespan=468,
    )

    # Job 1 (index 0): 3 道工序
    job1 = [
        [(0, 147), (1, 123), (2, 145)],   # Op1: M0=147, M1=123, M2=145
        [(3, 140), (1, 130)],              # Op2: M3=140, M1=130
        [(3, 150), (4, 160)],              # Op3: M3=150, M4=160
    ]

    # Job 2 (index 1): 3 道工序
    job2 = [
        [(0, 214), (2, 150)],             # Op1: M0=214, M2=150
        [(2, 87), (1, 66)],               # Op2: M2=87, M1=66
        [(4, 178), (5, 95)],              # Op3: M4=178, M5=95
    ]

    # Job 3 (index 2): 3 道工序
    job3 = [
        [(0, 87), (1, 62)],               # Op1: M0=87, M1=62
        [(2, 180), (3, 105)],             # Op2: M2=180, M3=105
        [(3, 190), (4, 100), (5, 153)],   # Op3: M3=190, M4=100, M5=153
    ]

    # Job 4 (index 3): 3 道工序
    job4 = [
        [(0, 87), (1, 65)],               # Op1: M0=87, M1=65
        [(4, 173)],                        # Op2: M4=173 (仅一台可选)
        [(3, 145), (5, 136)],             # Op3: M3=145, M5=136
    ]

    # Job 5 (index 4): 3 道工序
    job5 = [
        [(1, 123), (2, 145), (0, 128)],   # Op1: M1=123, M2=145, M0=128
        [(2, 86), (3, 65), (4, 47)],      # Op2: M2=86, M3=65, M4=47
        [(4, 110), (5, 85)],              # Op3: M4=110, M5=85
    ]

    instance.jobs = [job1, job2, job3, job4, job5]
    return instance


def print_instance(instance):
    """格式化打印实例信息"""
    print(f"Instance: {instance.name}")
    print(f"Jobs: {instance.n_jobs}, Machines: {instance.n_machines}")
    print(f"Total operations: {instance.total_operations}")
    if instance.optimal_makespan:
        print(f"Optimal makespan: {instance.optimal_makespan}")
    print()
    for i, job in enumerate(instance.jobs):
        print(f"  Job {i + 1}:")
        for j, op in enumerate(job):
            options = ", ".join(f"M{m}={t}" for m, t in op)
            print(f"    Op {j + 1}: [{options}]")
