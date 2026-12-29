// SPDX-License-Identifier: Apache-2.0 WITH LLVM-exception

export module beman.exemplar;

import std;

#define BEMAN_EXEMPLAR_INCLUDED_FROM_INTERFACE_UNIT
export {
#pragma clang diagnostic push
#pragma clang diagnostic ignored "-Winclude-angled-in-module-purview"
#include <beman/exemplar/exemplar.hpp>
#pragma clang diagnostic pop
}
