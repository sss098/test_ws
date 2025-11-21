// generated from rosidl_generator_c/resource/idl__struct.h.em
// with input from inspire_interfaces:msg/UInt16x6.idl
// generated code does not contain a copyright notice

#ifndef INSPIRE_INTERFACES__MSG__DETAIL__U_INT16X6__STRUCT_H_
#define INSPIRE_INTERFACES__MSG__DETAIL__U_INT16X6__STRUCT_H_

#ifdef __cplusplus
extern "C"
{
#endif

#include <stdbool.h>
#include <stddef.h>
#include <stdint.h>


// Constants defined in the message

/// Struct defined in msg/UInt16x6 in the package inspire_interfaces.
typedef struct inspire_interfaces__msg__UInt16x6
{
  uint16_t data[6];
} inspire_interfaces__msg__UInt16x6;

// Struct for a sequence of inspire_interfaces__msg__UInt16x6.
typedef struct inspire_interfaces__msg__UInt16x6__Sequence
{
  inspire_interfaces__msg__UInt16x6 * data;
  /// The number of valid items in data
  size_t size;
  /// The number of allocated items in data
  size_t capacity;
} inspire_interfaces__msg__UInt16x6__Sequence;

#ifdef __cplusplus
}
#endif

#endif  // INSPIRE_INTERFACES__MSG__DETAIL__U_INT16X6__STRUCT_H_
