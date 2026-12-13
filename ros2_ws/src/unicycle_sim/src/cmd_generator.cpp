#include <chrono>
#include <cmath>
#include <memory>
#include <rclcpp/executors.hpp>
#include <rclcpp/logging.hpp>
#include <rclcpp/node.hpp>
#include <rclcpp/time.hpp>
#include <rclcpp/utilities.hpp>
#include <geometry_msgs/msg/twist.hpp>
#include "nav_msgs/msg/odometry.hpp"
#include <optional>

class CommandGenerator : public rclcpp::Node
{
public:
  CommandGenerator():
  Node("command_generator")
  {
  this->declare_parameter("a_coeff",1.0);
  this->declare_parameter("T_period", 10.0);

  this->get_parameter("a_coeff",a_);
  this->get_parameter("T_period",T_);
  
  cmd_publisher = this->create_publisher<geometry_msgs::msg::Twist>("/cmd_vel", 10);
  RCLCPP_INFO(this->get_logger(), "Hello, node just started with a=%f , T=%f ",a_ ,T_);

  auto timer_callback = 
    [this]()-> void {
        if (!odom_received){
          return;
        }
        if (!start_t){
          start_t = now();
        }
        
        double t = (now()- this->start_t.value()).seconds();
        RCLCPP_DEBUG(this->get_logger(), "Timer callback : %f , parameters a=%f, T=%f ", t, a_, T_);
        
        double w0 = 2*M_PI / T_;
        double xd = a_ * w0 * cos(w0*t);
        double yd = a_ * w0 * cos(2*w0*t);
        double xdd = -a_* w0*w0 * sin(w0*t);
        double ydd = -a_* 2*w0*w0 * sin(2*w0*t);
        //double theta = atan2(yd, xd);
        double v = std::sqrt(xd*xd + yd*yd);
        double omega = ((xd*ydd) - (yd*xdd)) / (xd*xd + yd*yd);

        geometry_msgs::msg::Twist msg;
        msg.linear.x = v;
        msg.angular.z = omega; 
        cmd_publisher->publish(msg);
        RCLCPP_INFO(this->get_logger(), "Published linear x velocity:%f , angular z velocity:%f", v,omega);
      };

  auto clock_period = std::chrono::duration<double>(0.1);
  clock_timer_ = this->create_wall_timer(clock_period,timer_callback);

  auto sub_callback =
    [this](nav_msgs::msg::Odometry::SharedPtr)-> void {
        if(!odom_received){
          odom_received = true;
          RCLCPP_INFO(this->get_logger(), "Odometry received starting.");
          odom_sub_.reset();
        }
      };
  odom_sub_ = this->create_subscription<nav_msgs::msg::Odometry>("/odom", 10, sub_callback);

  }
private:
  rclcpp::Publisher<geometry_msgs::msg::Twist>::SharedPtr cmd_publisher;
  rclcpp::Subscription<nav_msgs::msg::Odometry>::SharedPtr odom_sub_;
  rclcpp::TimerBase::SharedPtr clock_timer_;
  std::optional<rclcpp::Time >start_t;
  bool odom_received = false;
  double a_;
  double T_;
  

};


int main(int argc, char **argv)
{
  rclcpp::init(argc, argv);
  rclcpp::spin(std::make_shared<CommandGenerator>());
  rclcpp::shutdown();
  return 0;
}
