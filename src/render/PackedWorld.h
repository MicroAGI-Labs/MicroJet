#pragma once
// The small scenery for a tablet (tools/pack_world.sh): the same tiles in a sixth of the space.
//   photos    HEIC, turned back into ASTC 6x6 while loading                       (a payload that starts like a HEIC file)
//   ground    heights in steps of a few cm with the steps smoothed out again,
//             land cover, both LZMA; exact near airports                          (top bit of the first length)
//   buildings and lights  by column, LZMA; inside the same files as the rest      (tile types 2 and 3)
#include <vector>
#include <cstdint>
#include <cstddef>
namespace pw {
typedef std::vector<uint8_t> Bytes;
bool isPhoto(const Bytes& b);
bool photo(const Bytes& heic, Bytes& astc, bool far = false);                                                          // 4 sizes of 528 px, as in a tile of the large scenery
Bytes packPhoto(const uint8_t* rgba528, double quality);
bool isGround(const Bytes& b);
bool ground(const Bytes& b, float hdr[4], std::vector<uint16_t>& h, std::vector<uint8_t>& at, bool wantAttr);
Bytes packGround(const float hdr[4], const std::vector<uint16_t>& h, const std::vector<uint8_t>& at, float step, int coverStep);
Bytes packRecords(const uint8_t* head, size_t nHead, const uint8_t* rec, size_t size, size_t n);      // head, then n records of the same size
bool records(const uint8_t* b, size_t nb, size_t nHead, size_t size, uint8_t* head, Bytes& rec);     // rec: n * size bytes
}
