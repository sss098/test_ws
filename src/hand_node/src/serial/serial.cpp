#include "serial/serial.h"

#include <fcntl.h>
#include <filesystem>
#include <iostream>
#include <sys/poll.h>
#include <termios.h>
#include <unistd.h>
#include <vector>

auto relative_time()
{
    using namespace std::chrono;
    return duration_cast<milliseconds>(steady_clock::now().time_since_epoch());
}

namespace serial
{
    serial_port::~serial_port()
    {
        ready_ = false;
        ::close(fd_);
    }

    int serial_port::open(const options& options)
    {
        return open(options.port, options.baudrate, options.databits, options.stopbits, options.parity);
    }

    int serial_port::open(const std::string& port, const uint32_t baudrate, const uint8_t databits,
                          const uint8_t stopbits, const uint8_t parity)
    {
        fd_ = ::open(port.c_str(), O_RDWR | O_NOCTTY | O_NONBLOCK);
        if (fd_ == -1) {
            return -1;
        }

        struct termios options{};
        tcgetattr(fd_, &options);

        options.c_iflag |= IGNPAR;
        options.c_cflag |= CLOCAL | CREAD;

        // baudrate
        cfsetspeed(&options, baudrate);

        // databits
        options.c_cflag &= ~CSIZE;
        switch (databits) {
        case 5:  options.c_cflag |= CS5; break;
        case 6:  options.c_cflag |= CS6; break;
        case 7:  options.c_cflag |= CS7; break;
        case 8:  options.c_cflag |= CS8; break;
        default: break;
        }

        // stopbits
        switch (stopbits) {
        case 1 /*1*/: options.c_cflag &= ~CSTOPB; break;
        case 2 /*2*/: options.c_cflag |= CSTOPB; break;
        default:      break;
        }

        // parity
        switch (parity) {
        case 0: // NONE
            options.c_iflag |= IGNPAR;
            options.c_cflag &= ~(PARENB | PARODD);
            break;
        case 1: // ODD
            options.c_iflag &= ~(IGNPAR | PARMRK);
            options.c_iflag |= INPCK;
            options.c_cflag |= (PARENB | PARODD);
            break;
        case 2: // EVEN
            options.c_iflag &= ~(IGNPAR | PARMRK);
            options.c_iflag |= INPCK;
            options.c_cflag |= PARENB;
            options.c_cflag &= ~PARODD;
            break;
        default: break;
        }

        // raw mode: disable all special processing of input and output characters
        cfmakeraw(&options);

        tcsetattr(fd_, TCSANOW, &options);

        ready_ = true;

        return 0;
    }

    void serial_port::flush() const { tcflush(fd_, TCIOFLUSH); }

    size_t serial_port::read(uint8_t *buffer, const size_t size) const
    {
        if (fd_ == -1) return 0;

        size_t bytes_read = 0;
        for (const auto ts = relative_time(); bytes_read < size;) {
            auto remaining = r_timeout_ - (relative_time() - ts);
            if (remaining.count() <= 0) break; // timeout

            // wait for descriptor to become ready.
            pollfd fds{ .fd = fd_, .events = POLLIN, .revents = 0 };
            if (::poll(&fds, 1, static_cast<int>(remaining.count())) < 0) break;

            // read
            const auto bytes = ::read(fd_, buffer + bytes_read, size - bytes_read);
            if (bytes < 0) break;

            bytes_read += bytes;
        }

        return bytes_read;
    }

    std::vector<uint8_t> serial_port::read(const size_t size) const
    {
        std::vector<uint8_t> buffer(size, 0);
        const auto           bytes = read(buffer.data(), size);
        buffer.resize(bytes);
        return buffer;
    }

    size_t serial_port::write(const uint8_t *buffer, const size_t size) const
    {
        if (fd_ == -1) return 0;

        size_t bytes_written = 0;
        for (const auto ts = relative_time(); bytes_written < size;) {
            auto remaining = w_timeout_ - (relative_time() - ts);
            if (remaining.count() <= 0) break; // timeout

            // wait for descriptor to become ready.
            pollfd fds{ .fd = fd_, .events = POLLOUT, .revents = 0 };
            if (::poll(&fds, 1, static_cast<int>(remaining.count())) < 0) break;

            // write
            const auto bytes = ::write(fd_, buffer + bytes_written, size - bytes_written);
            if (bytes < 0) break;

            bytes_written += bytes;
        }

        return bytes_written;
    }

    size_t serial_port::write(const std::vector<uint8_t>& buffer) const
    {
        return write(buffer.data(), buffer.size());
    }
} // namespace serial
