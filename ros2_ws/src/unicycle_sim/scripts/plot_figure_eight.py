#!/usr/bin/env python3
"""Lab 3: read a rosbag of the figure-eight run and plot it.

Plots:
  1. The robot path in the x-y plane (from /odom), with the ideal figure-eight for reference.
  2. The commanded linear velocity v(t) and angular velocity omega(t) (from /cmd_vel).

Run in a terminal where ROS is sourced:
  python3 plot_figure_eight.py <bag_dir> [--a 1.0] [--T 10.0] [--show]
The figures are saved as PNG files in <bag_dir>_plots/.
"""
import argparse
import math
from pathlib import Path

import matplotlib
import numpy as np
import rosbag2_py
from rclpy.serialization import deserialize_message
from rosidl_runtime_py.utilities import get_message


def read_bag(bag_dir):
    """Return {topic: [(bag_time_ns, message), ...]} for /odom and /cmd_vel."""
    reader = rosbag2_py.SequentialReader()
    reader.open(
        rosbag2_py.StorageOptions(uri=str(bag_dir), storage_id=''),  # '' = detect mcap or sqlite3
        rosbag2_py.ConverterOptions(input_serialization_format='cdr',
                                    output_serialization_format='cdr'),
    )
    msg_types = {t.name: get_message(t.type) for t in reader.get_all_topics_and_types()}
    data = {'/odom': [], '/cmd_vel': []}
    while reader.has_next():
        topic, raw, bag_time_ns = reader.read_next()
        if topic in data:
            data[topic].append((bag_time_ns, deserialize_message(raw, msg_types[topic])))
    return data


def yaw_from_quaternion(q):
    return math.atan2(2.0 * (q.w * q.z + q.x * q.y), 1.0 - 2.0 * (q.y * q.y + q.z * q.z))


def main():
    parser = argparse.ArgumentParser(description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('bag', type=Path, help='bag directory (the one with metadata.yaml)')
    parser.add_argument('--a', type=float, default=1.0, help='amplitude used in the run [m]')
    parser.add_argument('--T', type=float, default=10.0, help='lap time used in the run [s]')
    parser.add_argument('--show', action='store_true', help='also open the plots in a window')
    args = parser.parse_args()

    if not args.show:
        matplotlib.use('Agg')  # draw to files only, no window needed
    import matplotlib.pyplot as plt

    data = read_bag(args.bag)
    if not data['/odom'] or not data['/cmd_vel']:
        raise SystemExit(f"Bag needs /odom and /cmd_vel; found {len(data['/odom'])} odom "
                         f"and {len(data['/cmd_vel'])} cmd_vel messages.")

    # /odom has a header stamp: the time the simulator computed the pose.
    odom_t_ns = np.array([m.header.stamp.sec * 10**9 + m.header.stamp.nanosec
                          for _, m in data['/odom']], dtype=np.int64)
    x = np.array([m.pose.pose.position.x for _, m in data['/odom']])
    y = np.array([m.pose.pose.position.y for _, m in data['/odom']])
    theta = np.array([yaw_from_quaternion(m.pose.pose.orientation) for _, m in data['/odom']])

    # Twist has no header, so use the time the bag recorded each command.
    cmd_t_ns = np.array([t for t, _ in data['/cmd_vel']], dtype=np.int64)
    v = np.array([m.linear.x for _, m in data['/cmd_vel']])
    omega = np.array([m.angular.z for _, m in data['/cmd_vel']])

    # Common time axis starting at 0. Subtract in integer nanoseconds, then convert to seconds.
    t0 = min(odom_t_ns[0], cmd_t_ns[0])
    odom_t = (odom_t_ns - t0) * 1e-9
    cmd_t = (cmd_t_ns - t0) * 1e-9

    out_dir = args.bag.parent / f'{args.bag.name}_plots'
    out_dir.mkdir(exist_ok=True)

    # 1. Path in the x-y plane, against the ideal figure-eight.
    s = np.linspace(0.0, args.T, 1000)
    w0 = 2.0 * math.pi / args.T
    fig, ax = plt.subplots(figsize=(8, 5))
    ax.plot(args.a * np.sin(w0 * s), args.a * np.sin(w0 * s) * np.cos(w0 * s),
            '--', color='0.6', label=f'ideal (a={args.a:g}, T={args.T:g})')
    ax.plot(x, y, label='robot (/odom)')
    ax.plot(x[0], y[0], 'o', color='tab:green', label='start of recording')
    ax.plot(x[-1], y[-1], 's', color='tab:red', label='end of recording')
    ax.set_xlabel('x [m]')
    ax.set_ylabel('y [m]')
    ax.set_title('Robot trajectory')
    ax.axis('equal')
    ax.grid(True)
    ax.legend()
    fig.tight_layout()
    fig.savefig(out_dir / 'trajectory_xy.png', dpi=150)

    # 2. Commanded velocities over time.
    fig, (ax_v, ax_w) = plt.subplots(2, 1, sharex=True, figsize=(8, 6))
    ax_v.plot(cmd_t, v)
    ax_v.set_ylabel('v [m/s]')
    ax_v.set_title('Velocity commands (/cmd_vel)')
    ax_v.grid(True)
    ax_w.plot(cmd_t, omega)
    ax_w.set_ylabel('ω [rad/s]')
    ax_w.set_xlabel('time [s]')
    ax_w.grid(True)
    fig.tight_layout()
    fig.savefig(out_dir / 'velocity_commands.png', dpi=150)

    duration = odom_t[-1]
    print(f'odom: {len(x)} poses, cmd_vel: {len(v)} commands, duration {duration:.1f} s '
          f'({duration / args.T:.1f} laps)')
    print(f'x range [{x.min():+.3f}, {x.max():+.3f}] m (expected ±{args.a:g}), '
          f'y range [{y.min():+.3f}, {y.max():+.3f}] m (expected ±{args.a / 2:g})')
    print(f'final heading {math.degrees(theta[-1]):+.1f} deg')
    print(f'saved: {out_dir / "trajectory_xy.png"}')
    print(f'       {out_dir / "velocity_commands.png"}')

    if args.show:
        plt.show()


if __name__ == '__main__':
    main()
