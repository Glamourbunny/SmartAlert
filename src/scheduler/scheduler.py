# -*- coding: utf-8 -*-
"""
定时任务调度模块
"""
import time
import logging
from datetime import datetime
from apscheduler.schedulers.blocking import BlockingScheduler
from apscheduler.triggers.interval import IntervalTrigger
from apscheduler.triggers.cron import CronTrigger


class Scheduler:
    """任务调度器"""

    def __init__(self):
        self.scheduler = BlockingScheduler()
        self.tasks = []

    def add_interval_task(self, func, interval_seconds, task_name):
        """
        添加间隔任务

        Args:
            func: 任务函数
            interval_seconds: 间隔秒数
            task_name: 任务名称
        """
        self.scheduler.add_job(
            func,
            trigger=IntervalTrigger(seconds=interval_seconds),
            id=task_name,
            name=task_name,
            replace_existing=True
        )
        logging.info(f"添加间隔任务: {task_name}, 间隔 {interval_seconds}秒")

    def add_cron_task(self, func, cron_expr, task_name):
        """
        添加Cron任务

        Args:
            func: 任务函数
            cron_expr: Cron表达式，如 "0 9 * * *" (每天9点)
            task_name: 任务名称
        """
        self.scheduler.add_job(
            func,
            trigger=CronTrigger.from_crontab(cron_expr),
            id=task_name,
            name=task_name,
            replace_existing=True
        )
        logging.info(f"添加Cron任务: {task_name}, 表达式: {cron_expr}")

    def start(self):
        """启动调度器"""
        logging.info("任务调度器启动")
        try:
            self.scheduler.start()
        except (KeyboardInterrupt, SystemExit):
            logging.info("任务调度器停止")
            self.scheduler.shutdown()

    def stop(self):
        """停止调度器"""
        self.scheduler.shutdown()

    def list_tasks(self):
        """列出所有任务"""
        jobs = self.scheduler.get_jobs()
        for job in jobs:
            print(f"  - {job.id}: {job.next_run_time}")
