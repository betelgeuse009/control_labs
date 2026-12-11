#!/usr/bin/env python3
"""rclpy equivalent of cmd_generator.cpp's timer, with timer-period jitter measurement.

Run in a terminal where ROS is sourced:
  python3 tick_timer.py --ros-args -p rate_hz:=1000.0 -p log_ticks:=false
Stop it with Ctrl+C to print the statistics.
"""
import statistics
import time

import rclpy
from rclpy.executors import ExternalShutdownException
from rclpy.node import Node


class CommandGenerator(Node):

    def __init__(self):
        super().__init__('command_generator_py')
        self.rate_hz = self.declare_parameter('rate_hz', 10.0).value
        self.log_ticks = self.declare_parameter('log_ticks', True).value
        self.tick_count = 0
        self.stamps_ns = []
        self.get_logger().info('Hello, node just started.')
        self.timer = self.create_timer(1.0 / self.rate_hz, self.timer_callback)

    def timer_callback(self):
        # Take the timestamp first, so the measurement doesn't include the logging below.
        self.stamps_ns.append(time.monotonic_ns())
        if self.log_ticks:
            self.get_logger().info(f'Timer callback tick: {self.tick_count}')
        self.tick_count += 1

    def report(self):
        if len(self.stamps_ns) < 3:
            print('Not enough ticks to report.')
            return
        nominal_us = 1e6 / self.rate_hz
        periods_us = [(b - a) / 1e3 for a, b in zip(self.stamps_ns, self.stamps_ns[1:])]
        jitter_us = sorted(abs(p - nominal_us) for p in periods_us)
        p99_us = jitter_us[int(0.99 * (len(jitter_us) - 1))]
        print(f'ticks: {len(self.stamps_ns)}   nominal period: {nominal_us:.1f} us')
        print(f'period:   mean {statistics.mean(periods_us):.1f} us   '
              f'std {statistics.stdev(periods_us):.1f} us')
        print(f'|jitter|: mean {statistics.mean(jitter_us):.1f} us   '
              f'p99 {p99_us:.1f} us   max {jitter_us[-1]:.1f} us')


def main():
    rclpy.init()
    node = CommandGenerator()
    try:
        rclpy.spin(node)
    except (KeyboardInterrupt, ExternalShutdownException):
        pass
    finally:
        node.report()
        node.destroy_node()
        rclpy.try_shutdown()


if __name__ == '__main__':
    main()
