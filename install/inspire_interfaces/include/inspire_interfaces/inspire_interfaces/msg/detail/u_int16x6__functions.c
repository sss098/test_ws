// generated from rosidl_generator_c/resource/idl__functions.c.em
// with input from inspire_interfaces:msg/UInt16x6.idl
// generated code does not contain a copyright notice
#include "inspire_interfaces/msg/detail/u_int16x6__functions.h"

#include <assert.h>
#include <stdbool.h>
#include <stdlib.h>
#include <string.h>

#include "rcutils/allocator.h"


bool
inspire_interfaces__msg__UInt16x6__init(inspire_interfaces__msg__UInt16x6 * msg)
{
  if (!msg) {
    return false;
  }
  // data
  return true;
}

void
inspire_interfaces__msg__UInt16x6__fini(inspire_interfaces__msg__UInt16x6 * msg)
{
  if (!msg) {
    return;
  }
  // data
}

bool
inspire_interfaces__msg__UInt16x6__are_equal(const inspire_interfaces__msg__UInt16x6 * lhs, const inspire_interfaces__msg__UInt16x6 * rhs)
{
  if (!lhs || !rhs) {
    return false;
  }
  // data
  for (size_t i = 0; i < 6; ++i) {
    if (lhs->data[i] != rhs->data[i]) {
      return false;
    }
  }
  return true;
}

bool
inspire_interfaces__msg__UInt16x6__copy(
  const inspire_interfaces__msg__UInt16x6 * input,
  inspire_interfaces__msg__UInt16x6 * output)
{
  if (!input || !output) {
    return false;
  }
  // data
  for (size_t i = 0; i < 6; ++i) {
    output->data[i] = input->data[i];
  }
  return true;
}

inspire_interfaces__msg__UInt16x6 *
inspire_interfaces__msg__UInt16x6__create()
{
  rcutils_allocator_t allocator = rcutils_get_default_allocator();
  inspire_interfaces__msg__UInt16x6 * msg = (inspire_interfaces__msg__UInt16x6 *)allocator.allocate(sizeof(inspire_interfaces__msg__UInt16x6), allocator.state);
  if (!msg) {
    return NULL;
  }
  memset(msg, 0, sizeof(inspire_interfaces__msg__UInt16x6));
  bool success = inspire_interfaces__msg__UInt16x6__init(msg);
  if (!success) {
    allocator.deallocate(msg, allocator.state);
    return NULL;
  }
  return msg;
}

void
inspire_interfaces__msg__UInt16x6__destroy(inspire_interfaces__msg__UInt16x6 * msg)
{
  rcutils_allocator_t allocator = rcutils_get_default_allocator();
  if (msg) {
    inspire_interfaces__msg__UInt16x6__fini(msg);
  }
  allocator.deallocate(msg, allocator.state);
}


bool
inspire_interfaces__msg__UInt16x6__Sequence__init(inspire_interfaces__msg__UInt16x6__Sequence * array, size_t size)
{
  if (!array) {
    return false;
  }
  rcutils_allocator_t allocator = rcutils_get_default_allocator();
  inspire_interfaces__msg__UInt16x6 * data = NULL;

  if (size) {
    data = (inspire_interfaces__msg__UInt16x6 *)allocator.zero_allocate(size, sizeof(inspire_interfaces__msg__UInt16x6), allocator.state);
    if (!data) {
      return false;
    }
    // initialize all array elements
    size_t i;
    for (i = 0; i < size; ++i) {
      bool success = inspire_interfaces__msg__UInt16x6__init(&data[i]);
      if (!success) {
        break;
      }
    }
    if (i < size) {
      // if initialization failed finalize the already initialized array elements
      for (; i > 0; --i) {
        inspire_interfaces__msg__UInt16x6__fini(&data[i - 1]);
      }
      allocator.deallocate(data, allocator.state);
      return false;
    }
  }
  array->data = data;
  array->size = size;
  array->capacity = size;
  return true;
}

void
inspire_interfaces__msg__UInt16x6__Sequence__fini(inspire_interfaces__msg__UInt16x6__Sequence * array)
{
  if (!array) {
    return;
  }
  rcutils_allocator_t allocator = rcutils_get_default_allocator();

  if (array->data) {
    // ensure that data and capacity values are consistent
    assert(array->capacity > 0);
    // finalize all array elements
    for (size_t i = 0; i < array->capacity; ++i) {
      inspire_interfaces__msg__UInt16x6__fini(&array->data[i]);
    }
    allocator.deallocate(array->data, allocator.state);
    array->data = NULL;
    array->size = 0;
    array->capacity = 0;
  } else {
    // ensure that data, size, and capacity values are consistent
    assert(0 == array->size);
    assert(0 == array->capacity);
  }
}

inspire_interfaces__msg__UInt16x6__Sequence *
inspire_interfaces__msg__UInt16x6__Sequence__create(size_t size)
{
  rcutils_allocator_t allocator = rcutils_get_default_allocator();
  inspire_interfaces__msg__UInt16x6__Sequence * array = (inspire_interfaces__msg__UInt16x6__Sequence *)allocator.allocate(sizeof(inspire_interfaces__msg__UInt16x6__Sequence), allocator.state);
  if (!array) {
    return NULL;
  }
  bool success = inspire_interfaces__msg__UInt16x6__Sequence__init(array, size);
  if (!success) {
    allocator.deallocate(array, allocator.state);
    return NULL;
  }
  return array;
}

void
inspire_interfaces__msg__UInt16x6__Sequence__destroy(inspire_interfaces__msg__UInt16x6__Sequence * array)
{
  rcutils_allocator_t allocator = rcutils_get_default_allocator();
  if (array) {
    inspire_interfaces__msg__UInt16x6__Sequence__fini(array);
  }
  allocator.deallocate(array, allocator.state);
}

bool
inspire_interfaces__msg__UInt16x6__Sequence__are_equal(const inspire_interfaces__msg__UInt16x6__Sequence * lhs, const inspire_interfaces__msg__UInt16x6__Sequence * rhs)
{
  if (!lhs || !rhs) {
    return false;
  }
  if (lhs->size != rhs->size) {
    return false;
  }
  for (size_t i = 0; i < lhs->size; ++i) {
    if (!inspire_interfaces__msg__UInt16x6__are_equal(&(lhs->data[i]), &(rhs->data[i]))) {
      return false;
    }
  }
  return true;
}

bool
inspire_interfaces__msg__UInt16x6__Sequence__copy(
  const inspire_interfaces__msg__UInt16x6__Sequence * input,
  inspire_interfaces__msg__UInt16x6__Sequence * output)
{
  if (!input || !output) {
    return false;
  }
  if (output->capacity < input->size) {
    const size_t allocation_size =
      input->size * sizeof(inspire_interfaces__msg__UInt16x6);
    rcutils_allocator_t allocator = rcutils_get_default_allocator();
    inspire_interfaces__msg__UInt16x6 * data =
      (inspire_interfaces__msg__UInt16x6 *)allocator.reallocate(
      output->data, allocation_size, allocator.state);
    if (!data) {
      return false;
    }
    // If reallocation succeeded, memory may or may not have been moved
    // to fulfill the allocation request, invalidating output->data.
    output->data = data;
    for (size_t i = output->capacity; i < input->size; ++i) {
      if (!inspire_interfaces__msg__UInt16x6__init(&output->data[i])) {
        // If initialization of any new item fails, roll back
        // all previously initialized items. Existing items
        // in output are to be left unmodified.
        for (; i-- > output->capacity; ) {
          inspire_interfaces__msg__UInt16x6__fini(&output->data[i]);
        }
        return false;
      }
    }
    output->capacity = input->size;
  }
  output->size = input->size;
  for (size_t i = 0; i < input->size; ++i) {
    if (!inspire_interfaces__msg__UInt16x6__copy(
        &(input->data[i]), &(output->data[i])))
    {
      return false;
    }
  }
  return true;
}
