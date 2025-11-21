#ifndef RH56DFTP_HAND_NODE_H
#define RH56DFTP_HAND_NODE_H

#include "inspire_interfaces/msg/u_int16x6.hpp"
#include "serial/serial.h"

#include <rclcpp/rclcpp.hpp>

namespace inspire {
    using namespace std::chrono_literals;

    class HandNode final : public rclcpp::Node {
    public:
        HandNode(const std::string &node_name, const std::string &ns);

    private:
        std::unordered_map<std::string, std::shared_ptr<rclcpp::SubscriptionBase> > subs_{};

        rclcpp::TimerBase::SharedPtr timer_{};

        serial::serial_port serial_{};
    };
} // namespace inspire

#endif // RH56DFTP_HAND_NODE_H
