#include "inspire/hand_node.h"

int main(int argc, char **argv)
{
    rclcpp::init(argc, argv);

    rclcpp::spin(std::make_shared<inspire::HandNode>("hand", "inspire"));
    rclcpp::shutdown();

    return 0;
}
