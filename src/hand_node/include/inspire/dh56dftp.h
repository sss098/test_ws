#ifndef RH56DFTP_DH56DFTP_H
#define RH56DFTP_DH56DFTP_H

#include "serial/serial.h"

#include <array>
#include <cstring>
#include <vector>

namespace inspire
{
    enum class reg_t : uint16_t
    {
        HAND_ID           = 1000, // 1 byte, W/R
        REDU_RATIO        = 1002, // 1 byte, W/R
        CLEAR_ERROR       = 1004, // 1 byte, W/R
        SAVE_ERROR        = 1005, // 1 byte, W/R
        RESET_PARA        = 1006, // 1 byte, W/R
        GESTURE_FORCE_CLB = 1009, // 1 byte, W / R
        DEFAULT_SPEED_SET = 1032, // 6 short|12 bytes, W/R
        DEFAULT_FORCE_SET = 1044, // 6 short|12 bytes, W/R
        POS_SET           = 1474, // 6 short|12 bytes, W/R
        ANGLE_SET         = 1486, // 6 short|12 bytes, W/R
        FORCE_SET         = 1498, // 6 short|12 bytes, W/R
        SPEED_SET         = 1522, // 6 short|12 bytes, W/R
        POS_ACT           = 1534, // 6 short|12 bytes, /R
        ANGLE_ACT         = 1546, // 6 short|12 bytes, /R
        FORCE_ACT         = 1582, // 6 short|12 bytes, /R
        CURRENT           = 1594, // 6 short|12 bytes, /R
        ERROR             = 1606, // 6 bytes, /R
        STATUS            = 1612, // 6 bytes, /R
        TEMP              = 1612, // 6 bytes, /R
        TACTILE_F11       = 3000, // 18 bytes, /R
        TACTILE_F12       = 3018, // 192 bytes, /R
        TACTILE_F13       = 3210, // 160 bytes, /R
        TACTILE_F21       = 3370, // 18 bytes, /R
        TACTILE_F22       = 3388, // 192 bytes, /R
        TACTILE_F23       = 3580, // 160 bytes, /R
        TACTILE_F31       = 3740, // 192 bytes, /R
        TACTILE_F32       = 3758, // 192 bytes, /R
        TACTILE_F33       = 3950, // 160 bytes, /R
        TACTILE_F41       = 4110, // 18 bytes, /R
        TACTILE_F42       = 4128, // 192 bytes, /R
        TACTILE_F43       = 4320, // 160 bytes, /R
        TACTILE_F51       = 4480, // 18 bytes, /R
        TACTILE_F52       = 4498, // 192 bytes, /R
        TACTILE_F53       = 4690, // 18 bytes, /R
        TACTILE_F54       = 4709, // 192 bytes, /R
        TACTILE_F61       = 4900, // 224 bytes, /R
    };

    std::vector<uint8_t> read(serial::serial_port& serial, uint8_t id, reg_t reg, uint8_t size);

    std::vector<uint16_t> get_pos(serial::serial_port& serial, uint8_t id);
    std::vector<uint16_t> get_angle(serial::serial_port& serial, uint8_t id);
    std::vector<uint16_t> get_force(serial::serial_port& serial, uint8_t id);

    ///

    std::vector<uint8_t> write(serial::serial_port& serial, const uint8_t id, const reg_t reg,
                               const void *buffer, size_t size);

    template<typename T>
    std::vector<uint8_t> write(serial::serial_port& serial, const uint8_t id, const reg_t reg,
                               const std::vector<T>& data)
    {
        return write(serial, id, reg, data.data(), data.size() * sizeof(T));
    }

    template<typename T, size_t N>
    std::vector<uint8_t> write(serial::serial_port& serial, const uint8_t id, const reg_t reg,
                               const std::array<T, N>& data)
    {
        return write(serial, id, reg, data.data(), N * sizeof(T));
    }
} // namespace inspire

#endif // RH56DFTP_DH56DFTP_H
