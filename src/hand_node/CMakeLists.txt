cmake_minimum_required(VERSION 3.20)
project(inspire)

set(CMAKE_CXX_STANDARD 20)
set(CMAKE_CXX_STANDARD_REQUIRED ON)
set(CMAKE_CXX_EXTENSIONS ON)

if(CMAKE_COMPILER_IS_GNUCXX OR CMAKE_CXX_COMPILER_ID MATCHES "Clang")
  add_compile_options(-Wall -Wextra -Wpedantic)
endif()

# find dependencies
find_package(ament_cmake REQUIRED)
find_package(rclcpp REQUIRED)
find_package(std_msgs REQUIRED)
find_package(sensor_msgs REQUIRED)
find_package(inspire_interfaces REQUIRED)
find_package(fmt REQUIRED)

file(GLOB_RECURSE SOURCES src/*.cpp)
add_executable(hand ${SOURCES})

target_include_directories(hand PRIVATE include)
ament_target_dependencies(hand
  rclcpp
  std_msgs
  sensor_msgs
  inspire_interfaces
)

target_link_libraries(hand fmt::fmt)

install(TARGETS
  hand
  DESTINATION lib/${PROJECT_NAME}
)

ament_package()
