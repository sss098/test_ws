// generated from rosidl_generator_cpp/resource/idl__struct.hpp.em
// with input from inspire_interfaces:msg/UInt16x6.idl
// generated code does not contain a copyright notice

#ifndef INSPIRE_INTERFACES__MSG__DETAIL__U_INT16X6__STRUCT_HPP_
#define INSPIRE_INTERFACES__MSG__DETAIL__U_INT16X6__STRUCT_HPP_

#include <algorithm>
#include <array>
#include <memory>
#include <string>
#include <vector>

#include "rosidl_runtime_cpp/bounded_vector.hpp"
#include "rosidl_runtime_cpp/message_initialization.hpp"


#ifndef _WIN32
# define DEPRECATED__inspire_interfaces__msg__UInt16x6 __attribute__((deprecated))
#else
# define DEPRECATED__inspire_interfaces__msg__UInt16x6 __declspec(deprecated)
#endif

namespace inspire_interfaces
{

namespace msg
{

// message struct
template<class ContainerAllocator>
struct UInt16x6_
{
  using Type = UInt16x6_<ContainerAllocator>;

  explicit UInt16x6_(rosidl_runtime_cpp::MessageInitialization _init = rosidl_runtime_cpp::MessageInitialization::ALL)
  {
    if (rosidl_runtime_cpp::MessageInitialization::ALL == _init ||
      rosidl_runtime_cpp::MessageInitialization::ZERO == _init)
    {
      std::fill<typename std::array<uint16_t, 6>::iterator, uint16_t>(this->data.begin(), this->data.end(), 0);
    }
  }

  explicit UInt16x6_(const ContainerAllocator & _alloc, rosidl_runtime_cpp::MessageInitialization _init = rosidl_runtime_cpp::MessageInitialization::ALL)
  : data(_alloc)
  {
    if (rosidl_runtime_cpp::MessageInitialization::ALL == _init ||
      rosidl_runtime_cpp::MessageInitialization::ZERO == _init)
    {
      std::fill<typename std::array<uint16_t, 6>::iterator, uint16_t>(this->data.begin(), this->data.end(), 0);
    }
  }

  // field types and members
  using _data_type =
    std::array<uint16_t, 6>;
  _data_type data;

  // setters for named parameter idiom
  Type & set__data(
    const std::array<uint16_t, 6> & _arg)
  {
    this->data = _arg;
    return *this;
  }

  // constant declarations

  // pointer types
  using RawPtr =
    inspire_interfaces::msg::UInt16x6_<ContainerAllocator> *;
  using ConstRawPtr =
    const inspire_interfaces::msg::UInt16x6_<ContainerAllocator> *;
  using SharedPtr =
    std::shared_ptr<inspire_interfaces::msg::UInt16x6_<ContainerAllocator>>;
  using ConstSharedPtr =
    std::shared_ptr<inspire_interfaces::msg::UInt16x6_<ContainerAllocator> const>;

  template<typename Deleter = std::default_delete<
      inspire_interfaces::msg::UInt16x6_<ContainerAllocator>>>
  using UniquePtrWithDeleter =
    std::unique_ptr<inspire_interfaces::msg::UInt16x6_<ContainerAllocator>, Deleter>;

  using UniquePtr = UniquePtrWithDeleter<>;

  template<typename Deleter = std::default_delete<
      inspire_interfaces::msg::UInt16x6_<ContainerAllocator>>>
  using ConstUniquePtrWithDeleter =
    std::unique_ptr<inspire_interfaces::msg::UInt16x6_<ContainerAllocator> const, Deleter>;
  using ConstUniquePtr = ConstUniquePtrWithDeleter<>;

  using WeakPtr =
    std::weak_ptr<inspire_interfaces::msg::UInt16x6_<ContainerAllocator>>;
  using ConstWeakPtr =
    std::weak_ptr<inspire_interfaces::msg::UInt16x6_<ContainerAllocator> const>;

  // pointer types similar to ROS 1, use SharedPtr / ConstSharedPtr instead
  // NOTE: Can't use 'using' here because GNU C++ can't parse attributes properly
  typedef DEPRECATED__inspire_interfaces__msg__UInt16x6
    std::shared_ptr<inspire_interfaces::msg::UInt16x6_<ContainerAllocator>>
    Ptr;
  typedef DEPRECATED__inspire_interfaces__msg__UInt16x6
    std::shared_ptr<inspire_interfaces::msg::UInt16x6_<ContainerAllocator> const>
    ConstPtr;

  // comparison operators
  bool operator==(const UInt16x6_ & other) const
  {
    if (this->data != other.data) {
      return false;
    }
    return true;
  }
  bool operator!=(const UInt16x6_ & other) const
  {
    return !this->operator==(other);
  }
};  // struct UInt16x6_

// alias to use template instance with default allocator
using UInt16x6 =
  inspire_interfaces::msg::UInt16x6_<std::allocator<void>>;

// constant definitions

}  // namespace msg

}  // namespace inspire_interfaces

#endif  // INSPIRE_INTERFACES__MSG__DETAIL__U_INT16X6__STRUCT_HPP_
