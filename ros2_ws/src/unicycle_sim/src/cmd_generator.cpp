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
  }
private:
  rclcpp::Publisher<geometry_msgs::msg::Twist>::SharedPtr cmd_publisher;
  rclcpp::TimerBase::SharedPtr clock_timer_;
  int tick_count;
  

};


int main(int argc, char **argv)
{
  rclcpp::init(argc, argv);
  rclcpp::spin(std::make_shared<CommandGenerator>());
  rclcpp::shutdown();
  return 0;
}
