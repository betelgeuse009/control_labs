#include <chrono>
#include <memory>
#include <rclcpp/executors.hpp>
#include <rclcpp/logging.hpp>
#include <rclcpp/node.hpp>
#include <rclcpp/time.hpp>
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
        double current_t = (now()- this->start_t).seconds();
        RCLCPP_INFO(this->get_logger(), "Timer callback tick: %f", current_t);
      };

  auto clock_period = std::chrono::duration<double>(0.1);
  clock_timer_ = this->create_wall_timer(clock_period,timer_callback);

  }
private:
  rclcpp::Publisher<geometry_msgs::msg::Twist>::SharedPtr cmd_publisher;
  rclcpp::TimerBase::SharedPtr clock_timer_;
  rclcpp::Time start_t = now();
  int tick_count_ = 0;
  

};


int main(int argc, char **argv)
{
  rclcpp::init(argc, argv);
  rclcpp::spin(std::make_shared<CommandGenerator>());
  rclcpp::shutdown();
  return 0;
}
