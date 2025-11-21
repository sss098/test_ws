// generated from rosidl_generator_cpp/resource/idl__traits.hpp.em
// with input from inspire_interfaces:msg/UInt16x6.idl
// generated code does not contain a copyright notice

#ifndef INSPIRE_INTERFACES__MSG__DETAIL__U_INT16X6__TRAITS_HPP_
#define INSPIRE_INTERFACES__MSG__DETAIL__U_INT16X6__TRAITS_HPP_

#include <stdint.h>

#include <sstream>
#include <string>
#include <type_traits>

#include "inspire_interfaces/msg/detail/u_int16x6__struct.hpp"
#include "rosidl_runtime_cpp/traits.hpp"

namespace inspire_interfaces
{

namespace msg
{

inline void to_flow_style_yaml(
  const UInt16x6 & msg,
  std::ostream & out)
{
  out << "{";
  // member: data
  {
    if (msg.data.size() == 0) {
      out << "data: []";
    } else {
      out << "data: [";
      size_t pending_items = msg.data.size();
      for (auto item : msg.data) {
        rosidl_generator_traits::value_to_yaml(item, out);
        if (--pending_items > 0) {
          out << ", ";
        }
      }
      out << "]";
    }
  }
  out << "}";
}  // NOLINT(readability/fn_size)

inline void to_block_style_yaml(
  const UInt16x6 & msg,
  std::ostream & out, size_t indentation = 0)
{
  // member: data
  {
    if (indentation > 0) {
      out << std::string(indentation, ' ');
    }
    if (msg.data.size() == 0) {
      out << "data: []\n";
    } else {
      out << "data:\n";
      for (auto item : msg.data) {
        if (indentation > 0) {
          out << std::string(indentation, ' ');
        }
        out << "- ";
        rosidl_generator_traits::value_to_yaml(item, out);
        out << "\n";
      }
    }
  }
}  // NOLINT(readability/fn_size)

inline std::string to_yaml(const UInt16x6 & msg, bool use_flow_style = false)
{
  std::ostringstream out;
  if (use_flow_style) {
    to_flow_style_yaml(msg, out);
  } else {
    to_block_style_yaml(msg, out);
  }
  return out.str();
}

}  // namespace msg

}  // namespace inspire_interfaces

namespace rosidl_generator_traits
{

[[deprecated("use inspire_interfaces::msg::to_block_style_yaml() instead")]]
inline void to_yaml(
  const inspire_interfaces::msg::UInt16x6 & msg,
  std::ostream & out, size_t indentation = 0)
{
  inspire_interfaces::msg::to_block_style_yaml(msg, out, indentation);
}

[[deprecated("use inspire_interfaces::msg::to_yaml() instead")]]
inline std::string to_yaml(const inspire_interfaces::msg::UInt16x6 & msg)
{
  return inspire_interfaces::msg::to_yaml(msg);
}

template<>
inline const char * data_type<inspire_interfaces::msg::UInt16x6>()
{
  return "inspire_interfaces::msg::UInt16x6";
}

template<>
inline const char * name<inspire_interfaces::msg::UInt16x6>()
{
  return "inspire_interfaces/msg/UInt16x6";
}

template<>
struct has_fixed_size<inspire_interfaces::msg::UInt16x6>
  : std::integral_constant<bool, true> {};

template<>
struct has_bounded_size<inspire_interfaces::msg::UInt16x6>
  : std::integral_constant<bool, true> {};

template<>
struct is_message<inspire_interfaces::msg::UInt16x6>
  : std::true_type {};

}  // namespace rosidl_generator_traits

#endif  // INSPIRE_INTERFACES__MSG__DETAIL__U_INT16X6__TRAITS_HPP_
