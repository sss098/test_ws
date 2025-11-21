# generated from ament/cmake/core/templates/nameConfig.cmake.in

# prevent multiple inclusion
if(_inspire_CONFIG_INCLUDED)
  # ensure to keep the found flag the same
  if(NOT DEFINED inspire_FOUND)
    # explicitly set it to FALSE, otherwise CMake will set it to TRUE
    set(inspire_FOUND FALSE)
  elseif(NOT inspire_FOUND)
    # use separate condition to avoid uninitialized variable warning
    set(inspire_FOUND FALSE)
  endif()
  return()
endif()
set(_inspire_CONFIG_INCLUDED TRUE)

# output package information
if(NOT inspire_FIND_QUIETLY)
  message(STATUS "Found inspire: 0.0.0 (${inspire_DIR})")
endif()

# warn when using a deprecated package
if(NOT "" STREQUAL "")
  set(_msg "Package 'inspire' is deprecated")
  # append custom deprecation text if available
  if(NOT "" STREQUAL "TRUE")
    set(_msg "${_msg} ()")
  endif()
  # optionally quiet the deprecation message
  if(NOT ${inspire_DEPRECATED_QUIET})
    message(DEPRECATION "${_msg}")
  endif()
endif()

# flag package as ament-based to distinguish it after being find_package()-ed
set(inspire_FOUND_AMENT_PACKAGE TRUE)

# include all config extra files
set(_extras "")
foreach(_extra ${_extras})
  include("${inspire_DIR}/${_extra}")
endforeach()
