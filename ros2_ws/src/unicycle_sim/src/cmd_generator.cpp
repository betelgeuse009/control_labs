#include <chrono>
#include <memory>
#include <rclcpp/executors.hpp>
#include <rclcpp/logging.hpp>
#include <rclcpp/node.hpp>
#include <rclcpp/utilities.hpp>
#include <geometry_msgs/msg/twist.hpp>
#include "std_msgs/msg/string.hpp"
class CommandGenerator : public rclcpp::Node
{
public:
  CommandGenerator():
  Node("command_generator")
  {
  cmd_publisher = this->create_publisher<geometry_msgs::msg::Twist>("/cmd_vel", 10);
  RCLCPP_INFO(this->get_logger(), "Hello, node just started.");

  auto timer_callback = 
    [this]()-> void {
        RCLCPP_INFO(this->get_logger(), "Timer callback tick: %d",this->tick_count_++);
      };

  auto clock_period = std::chrono::duration<double>(0.1);
  clock_timer_ = this->create_wall_timer(clock_period,timer_callback);

  }
private:
  rclcpp::Publisher<geometry_msgs::msg::Twist>::SharedPtr cmd_publisher;
  rclcpp::TimerBase::SharedPtr clock_timer_;
  int tick_count_ = 0;
  

};


int main(int argc, char **argv)
{
  rclcpp::init(argc, argv);
  rclcpp::spin(std::make_shared<CommandGenerator>());
  rclcpp::shutdown();
  return 0;
}
