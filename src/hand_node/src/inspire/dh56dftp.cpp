#include "inspire/dh56dftp.h"

#include <cstring>
#include <mutex>
#include <thread>

namespace inspire
{
    static std::mutex mtx_{};

    std::vector<uint8_t> read(serial::serial_port& serial, const uint8_t id, const reg_t reg,
                              const uint8_t size)
    {
        std::vector<uint8_t> cmd(9, {});
        cmd[0] = 0xEB;
        cmd[1] = 0x90;
        cmd[2] = id;
        cmd[3] = 0x04;
        cmd[4] = 0x11; // R
        std::memcpy(cmd.data() + 5, &reg, 2);
        cmd[7] = size;

        uint8_t checksum = 0;
        for (size_t idx = 2; idx < 9; ++idx) {
            checksum += cmd[idx];
        }
        cmd[8] = checksum;

        std::scoped_lock lock(mtx_);
        if (serial.write(cmd) == cmd.size()) {
            const auto response = serial.read(size + 8);
            if (response.size() == static_cast<size_t>(size + 8)) {
                if (response[0] == 0x90 && response[1] == 0xEB && response[2] == id &&
                    response[3] == size + 3 && response[4] == 0x11 && cmd[5] == response[5] &&
                    cmd[6] == response[6]) {
                    return std::vector<uint8_t>(response.data() + 7, response.data() + 7 + size);
                }
            }
        }

        return {};
    }

    std::vector<uint16_t> get_pos(serial::serial_port& serial, uint8_t id)
    {
        const auto response = read(serial, id, reg_t::POS_ACT, 12);
        if (response.empty()) return {};

        return { reinterpret_cast<const uint16_t *>(response.data()),
                 reinterpret_cast<const uint16_t *>(response.data()) + 6 };
    }

    std::vector<uint16_t> get_angle(serial::serial_port& serial, uint8_t id)
    {
        const auto response = read(serial, id, reg_t::ANGLE_ACT, 12);
        if (response.empty()) return {};

        return { reinterpret_cast<const uint16_t *>(response.data()),
                 reinterpret_cast<const uint16_t *>(response.data()) + 6 };
    }

    std::vector<uint16_t> get_force(serial::serial_port& serial, uint8_t id)
    {
        const auto response = read(serial, id, reg_t::FORCE_ACT, 12);
        if (response.empty()) return {};

        return { reinterpret_cast<const uint16_t *>(response.data()),
                 reinterpret_cast<const uint16_t *>(response.data()) + 6 };
    }

    std::vector<uint8_t> write(serial::serial_port& serial, const uint8_t id, const reg_t reg,
                               const void *buffer, size_t size)
    {

        std::vector<uint8_t> cmd(size + 8, {});

        cmd[0] = 0xEB;
        cmd[1] = 0x90;
        cmd[2] = id;
        cmd[3] = static_cast<uint8_t>(size) + 3;
        cmd[4] = 0x12; // W
        std::memcpy(cmd.data() + 5, &reg, 2);
        std::memcpy(cmd.data() + 7, buffer, size);

        uint8_t checksum = 0;
        for (size_t idx = 2; idx < size + 7; ++idx) {
            checksum += cmd[idx];
        }
        cmd[size + 7] = checksum;

        std::scoped_lock lock(mtx_);
        if (serial.write(cmd) == cmd.size()) return serial.read(9);

        return {};
    }
} // namespace inspire
