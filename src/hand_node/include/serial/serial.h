#ifndef RH56DFTP_SERIAL_PORT_H
#define RH56DFTP_SERIAL_PORT_H

#include <chrono>
#include <string>
#include <vector>

namespace serial
{
    using namespace std::chrono_literals;

    struct options
    {
        std::string port{};
        uint32_t    baudrate{ 115200 };
        uint8_t     databits{ 8 };
        uint8_t     stopbits{ 1 };
        uint8_t     parity{ 0 };
    };

    class serial_port
    {
    public:
        serial_port() = default;

        serial_port(const serial_port&)            = delete;
        serial_port& operator=(const serial_port&) = delete;

        ~serial_port();

        //
        int open(const options& options);

        int open(const std::string& port, uint32_t baudrate, uint8_t databits, uint8_t stopbits,
                 uint8_t parity);

        [[nodiscard]] bool ready() const { return ready_; }

        void flush() const;

        void set_timeout(const std::chrono::milliseconds r_timeout,
                         const std::chrono::milliseconds w_timeout)
        {
            r_timeout_ = r_timeout;
            w_timeout_ = w_timeout;
        }

        size_t read(uint8_t *buffer, size_t size) const;

        [[nodiscard]] std::vector<uint8_t> read(size_t size) const;

        size_t write(const uint8_t *buffer, size_t size) const;

        [[nodiscard]] size_t write(const std::vector<uint8_t>& buffer) const;

    private:
        bool ready_{};

        std::chrono::milliseconds r_timeout_{ 100ms };
        std::chrono::milliseconds w_timeout_{ 100ms };

        // the file handle
        int fd_{ -1 };
    };
} // namespace serial

#endif //! RH56DFTP_SERIAL_PORT_H
