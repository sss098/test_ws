#include "inspire/hand_node.h"

#include "inspire/dh56dftp.h"

#include <chrono>
#include <fmt/format.h>
#include <fmt/ranges.h>
#include <rclcpp/rclcpp.hpp>
#include <sensor_msgs/msg/image.hpp>
#include <sensor_msgs/msg/joint_state.hpp>

#define PUB_TACTILE(NAME, M, N)                                                                            \
    {                                                                                                      \
        const auto td = inspire::read(serial_, 0x01, inspire::reg_t::TACTILE_F##NAME, M * N * 2);          \
                                                                                                           \
        auto img         = sensor_msgs::msg::Image{};                                                      \
        img.header.stamp = this->get_clock()->now();                                                       \
        img.encoding     = "mono16";                                                                       \
        img.width        = M;                                                                              \
        img.height       = N;                                                                              \
        img.step         = M * 2;                                                                          \
        img.data.resize(M * N * 2);                                                                        \
        std::memcpy(img.data.data(), td.data(), M * N * 2);                                                \
        pub_tactile_##NAME->publish(img);                                                                  \
    }

#define CREATE_PUB(TOPIC, TYPE, QOS)                                                                       \
    auto pub_##TOPIC = create_publisher<TYPE>(fmt::format("{}/{}", get_namespace(), #TOPIC), QOS);

#define CREATE_SUB(TOPIC, TYPE, QOS, CALLBACK)                                                             \
    {                                                                                                      \
        subs_[TOPIC] =                                                                                     \
            create_subscription<TYPE>(fmt::format("{}/{}", get_namespace(), TOPIC), QOS,                   \
                                      [this](const TYPE& msg) { CALLBACK });                               \
    }

namespace inspire
{
    HandNode::HandNode(const std::string& node_name, const std::string& ns)
        : rclcpp::Node(node_name, ns)
    {
        declare_parameter("port", "/dev/ttyUSB0");
        declare_parameter("baudrate", 115200);

        serial::options options{};
        get_parameter("port", options.port);
        get_parameter("baudrate", options.baudrate);

        if (serial_.open(options) < 0 || !serial_.ready()) {
            RCLCPP_ERROR(get_logger(),
                         fmt::format("failed to open the serial port: {}", options.port).c_str());

            return;
        }

        // subscribers
        CREATE_SUB("set_angle", inspire_interfaces::msg::UInt16x6, 10, {
            RCLCPP_INFO(get_logger(), fmt::format("set angle: {:>4}", fmt::join(msg.data, ", ")).c_str());

            inspire::write(serial_, 0x01, inspire::reg_t::ANGLE_SET, msg.data);
        });

        CREATE_SUB("set_speed", inspire_interfaces::msg::UInt16x6, 10, {
            RCLCPP_INFO(get_logger(), fmt::format("set angle: {:>4}", fmt::join(msg.data, ", ")).c_str());

            inspire::write(serial_, 0x01, inspire::reg_t::SPEED_SET, msg.data);
        });

        CREATE_SUB("set_force", inspire_interfaces::msg::UInt16x6, 10, {
            RCLCPP_INFO(get_logger(), fmt::format("set angle: {:>4}", fmt::join(msg.data, ", ")).c_str());

            inspire::write(serial_, 0x01, inspire::reg_t::FORCE_SET, msg.data);
        });

        // publishers
        CREATE_PUB(joint_states, sensor_msgs::msg::JointState, 10);
        CREATE_PUB(tactile_12, sensor_msgs::msg::Image, 10);
        CREATE_PUB(tactile_13, sensor_msgs::msg::Image, 10);
        CREATE_PUB(tactile_22, sensor_msgs::msg::Image, 10);
        CREATE_PUB(tactile_23, sensor_msgs::msg::Image, 10);
        CREATE_PUB(tactile_32, sensor_msgs::msg::Image, 10);
        CREATE_PUB(tactile_33, sensor_msgs::msg::Image, 10);
        CREATE_PUB(tactile_42, sensor_msgs::msg::Image, 10);
        CREATE_PUB(tactile_43, sensor_msgs::msg::Image, 10);
        CREATE_PUB(tactile_52, sensor_msgs::msg::Image, 10);
        CREATE_PUB(tactile_54, sensor_msgs::msg::Image, 10);
        CREATE_PUB(tactile_61, sensor_msgs::msg::Image, 10);

        timer_ = create_wall_timer(1000ms, [=, this] {
            // joint states
            {
                // const auto angles = inspire::get_angle(serial_, 0x01);

                // auto msg         = sensor_msgs::msg::JointState{};
                // msg.header.stamp = get_clock()->now();

                // for (size_t idx = 0; idx < angles.size(); ++idx) {
                //     msg.name.push_back(fmt::format("{}/{}/joint_{}", get_namespace(), get_name(), idx));
                //     msg.position.push_back(angles[idx]);
                // }
                // pub_joint_states->publish(msg);

                const auto angles = inspire::get_angle(serial_, 0x01);

                auto msg         = sensor_msgs::msg::JointState{};
                msg.header.stamp = get_clock()->now();

                if (angles.size() > 4) {
                    // 对应 hand_bridge.py 里的 mapped[3] 和 mapped[4]
                    msg.name.push_back(fmt::format("{}/{}/joint_{}", get_namespace(), get_name(), 2));
                    msg.position.push_back(angles[3]);

                    msg.name.push_back(fmt::format("{}/{}/joint_{}", get_namespace(), get_name(), 4));
                    msg.position.push_back(angles[4]);
                }

                pub_joint_states->publish(msg);

            }

            // tactile
            PUB_TACTILE(12, 8, 12);
            PUB_TACTILE(13, 8, 10);
            PUB_TACTILE(22, 8, 12);
            PUB_TACTILE(23, 8, 10);
            PUB_TACTILE(32, 8, 12);
            PUB_TACTILE(33, 8, 10);
            PUB_TACTILE(42, 8, 12);
            PUB_TACTILE(43, 8, 10);
            PUB_TACTILE(52, 8, 12);
            PUB_TACTILE(54, 8, 12);
            PUB_TACTILE(61, 8, 14);
        });
    }
} // namespace inspire
