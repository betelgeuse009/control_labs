#include <memory>
#include <rclcpp/executors.hpp>
#include <rclcpp/node.hpp>
#include <rclcpp/utilities.hpp>
#include <geometry_msgs/msg/twist.hpp>

class CommandGenerator : public rclcpp::Node
{
public:
  CommandGenerator():
  Node("command_generator")
  {
  cmd_publisher = this->create_publisher<geometry_msgs::msg::Twist>("/cmd_vel", 10);

  }
private:
  rclcpp::Publisher<geometry_msgs::msg::Twist>::SharedPtr cmd_publisher;

};


int main(int argc, char **argv)
{
  rclcpp::init(argc, argv);
  rclcpp::spin(std::make_shared<CommandGenerator>());
  rclcpp::shutdown();
  return 0;
}
