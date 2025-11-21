// generated from rosidl_generator_cpp/resource/idl__builder.hpp.em
// with input from inspire_interfaces:msg/UInt16x6.idl
// generated code does not contain a copyright notice

#ifndef INSPIRE_INTERFACES__MSG__DETAIL__U_INT16X6__BUILDER_HPP_
#define INSPIRE_INTERFACES__MSG__DETAIL__U_INT16X6__BUILDER_HPP_

#include <algorithm>
#include <utility>

#include "inspire_interfaces/msg/detail/u_int16x6__struct.hpp"
#include "rosidl_runtime_cpp/message_initialization.hpp"


namespace inspire_interfaces
{

namespace msg
{

namespace builder
{

class Init_UInt16x6_data
{
public:
  Init_UInt16x6_data()
  : msg_(::rosidl_runtime_cpp::MessageInitialization::SKIP)
  {}
  ::inspire_interfaces::msg::UInt16x6 data(::inspire_interfaces::msg::UInt16x6::_data_type arg)
  {
    msg_.data = std::move(arg);
    return std::move(msg_);
  }

private:
  ::inspire_interfaces::msg::UInt16x6 msg_;
};

}  // namespace builder

}  // namespace msg

template<typename MessageType>
auto build();

template<>
inline
auto build<::inspire_interfaces::msg::UInt16x6>()
{
  return inspire_interfaces::msg::builder::Init_UInt16x6_data();
}

}  // namespace inspire_interfaces

#endif  // INSPIRE_INTERFACES__MSG__DETAIL__U_INT16X6__BUILDER_HPP_
