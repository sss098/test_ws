// generated from rosidl_typesupport_introspection_c/resource/idl__type_support.c.em
// with input from inspire_interfaces:msg/UInt16x6.idl
// generated code does not contain a copyright notice

#include <stddef.h>
#include "inspire_interfaces/msg/detail/u_int16x6__rosidl_typesupport_introspection_c.h"
#include "inspire_interfaces/msg/rosidl_typesupport_introspection_c__visibility_control.h"
#include "rosidl_typesupport_introspection_c/field_types.h"
#include "rosidl_typesupport_introspection_c/identifier.h"
#include "rosidl_typesupport_introspection_c/message_introspection.h"
#include "inspire_interfaces/msg/detail/u_int16x6__functions.h"
#include "inspire_interfaces/msg/detail/u_int16x6__struct.h"


#ifdef __cplusplus
extern "C"
{
#endif

void inspire_interfaces__msg__UInt16x6__rosidl_typesupport_introspection_c__UInt16x6_init_function(
  void * message_memory, enum rosidl_runtime_c__message_initialization _init)
{
  // TODO(karsten1987): initializers are not yet implemented for typesupport c
  // see https://github.com/ros2/ros2/issues/397
  (void) _init;
  inspire_interfaces__msg__UInt16x6__init(message_memory);
}

void inspire_interfaces__msg__UInt16x6__rosidl_typesupport_introspection_c__UInt16x6_fini_function(void * message_memory)
{
  inspire_interfaces__msg__UInt16x6__fini(message_memory);
}

size_t inspire_interfaces__msg__UInt16x6__rosidl_typesupport_introspection_c__size_function__UInt16x6__data(
  const void * untyped_member)
{
  (void)untyped_member;
  return 6;
}

const void * inspire_interfaces__msg__UInt16x6__rosidl_typesupport_introspection_c__get_const_function__UInt16x6__data(
  const void * untyped_member, size_t index)
{
  const uint16_t * member =
    (const uint16_t *)(untyped_member);
  return &member[index];
}

void * inspire_interfaces__msg__UInt16x6__rosidl_typesupport_introspection_c__get_function__UInt16x6__data(
  void * untyped_member, size_t index)
{
  uint16_t * member =
    (uint16_t *)(untyped_member);
  return &member[index];
}

void inspire_interfaces__msg__UInt16x6__rosidl_typesupport_introspection_c__fetch_function__UInt16x6__data(
  const void * untyped_member, size_t index, void * untyped_value)
{
  const uint16_t * item =
    ((const uint16_t *)
    inspire_interfaces__msg__UInt16x6__rosidl_typesupport_introspection_c__get_const_function__UInt16x6__data(untyped_member, index));
  uint16_t * value =
    (uint16_t *)(untyped_value);
  *value = *item;
}

void inspire_interfaces__msg__UInt16x6__rosidl_typesupport_introspection_c__assign_function__UInt16x6__data(
  void * untyped_member, size_t index, const void * untyped_value)
{
  uint16_t * item =
    ((uint16_t *)
    inspire_interfaces__msg__UInt16x6__rosidl_typesupport_introspection_c__get_function__UInt16x6__data(untyped_member, index));
  const uint16_t * value =
    (const uint16_t *)(untyped_value);
  *item = *value;
}

static rosidl_typesupport_introspection_c__MessageMember inspire_interfaces__msg__UInt16x6__rosidl_typesupport_introspection_c__UInt16x6_message_member_array[1] = {
  {
    "data",  // name
    rosidl_typesupport_introspection_c__ROS_TYPE_UINT16,  // type
    0,  // upper bound of string
    NULL,  // members of sub message
    true,  // is array
    6,  // array size
    false,  // is upper bound
    offsetof(inspire_interfaces__msg__UInt16x6, data),  // bytes offset in struct
    NULL,  // default value
    inspire_interfaces__msg__UInt16x6__rosidl_typesupport_introspection_c__size_function__UInt16x6__data,  // size() function pointer
    inspire_interfaces__msg__UInt16x6__rosidl_typesupport_introspection_c__get_const_function__UInt16x6__data,  // get_const(index) function pointer
    inspire_interfaces__msg__UInt16x6__rosidl_typesupport_introspection_c__get_function__UInt16x6__data,  // get(index) function pointer
    inspire_interfaces__msg__UInt16x6__rosidl_typesupport_introspection_c__fetch_function__UInt16x6__data,  // fetch(index, &value) function pointer
    inspire_interfaces__msg__UInt16x6__rosidl_typesupport_introspection_c__assign_function__UInt16x6__data,  // assign(index, value) function pointer
    NULL  // resize(index) function pointer
  }
};

static const rosidl_typesupport_introspection_c__MessageMembers inspire_interfaces__msg__UInt16x6__rosidl_typesupport_introspection_c__UInt16x6_message_members = {
  "inspire_interfaces__msg",  // message namespace
  "UInt16x6",  // message name
  1,  // number of fields
  sizeof(inspire_interfaces__msg__UInt16x6),
  inspire_interfaces__msg__UInt16x6__rosidl_typesupport_introspection_c__UInt16x6_message_member_array,  // message members
  inspire_interfaces__msg__UInt16x6__rosidl_typesupport_introspection_c__UInt16x6_init_function,  // function to initialize message memory (memory has to be allocated)
  inspire_interfaces__msg__UInt16x6__rosidl_typesupport_introspection_c__UInt16x6_fini_function  // function to terminate message instance (will not free memory)
};

// this is not const since it must be initialized on first access
// since C does not allow non-integral compile-time constants
static rosidl_message_type_support_t inspire_interfaces__msg__UInt16x6__rosidl_typesupport_introspection_c__UInt16x6_message_type_support_handle = {
  0,
  &inspire_interfaces__msg__UInt16x6__rosidl_typesupport_introspection_c__UInt16x6_message_members,
  get_message_typesupport_handle_function,
};

ROSIDL_TYPESUPPORT_INTROSPECTION_C_EXPORT_inspire_interfaces
const rosidl_message_type_support_t *
ROSIDL_TYPESUPPORT_INTERFACE__MESSAGE_SYMBOL_NAME(rosidl_typesupport_introspection_c, inspire_interfaces, msg, UInt16x6)() {
  if (!inspire_interfaces__msg__UInt16x6__rosidl_typesupport_introspection_c__UInt16x6_message_type_support_handle.typesupport_identifier) {
    inspire_interfaces__msg__UInt16x6__rosidl_typesupport_introspection_c__UInt16x6_message_type_support_handle.typesupport_identifier =
      rosidl_typesupport_introspection_c__identifier;
  }
  return &inspire_interfaces__msg__UInt16x6__rosidl_typesupport_introspection_c__UInt16x6_message_type_support_handle;
}
#ifdef __cplusplus
}
#endif
