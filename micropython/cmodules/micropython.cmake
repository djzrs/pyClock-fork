cmake_minimum_required(VERSION 3.16)

set(PYCLOCK_01STUDIO_DIR "${MICROPY_PORT_DIR}/01studio")
set(PYCLOCK_PICTURE_DIR "${PYCLOCK_01STUDIO_DIR}/picture")

set(PYCLOCK_SOURCES
    "${PYCLOCK_01STUDIO_DIR}/modtftlcd.c"
    "${PYCLOCK_01STUDIO_DIR}/ST7789.c"
    "${PYCLOCK_01STUDIO_DIR}/lcd_spibus.c"
    "${PYCLOCK_PICTURE_DIR}/bmp.c"
    "${PYCLOCK_PICTURE_DIR}/piclib.c"
    "${PYCLOCK_PICTURE_DIR}/tjpgd.c"
)

foreach(source IN LISTS PYCLOCK_SOURCES)
    if(NOT EXISTS "${source}")
        message(FATAL_ERROR "Missing pyClock source file: ${source}")
    endif()
endforeach()

target_sources(usermod INTERFACE ${PYCLOCK_SOURCES})
target_include_directories(usermod INTERFACE
    "${MICROPY_DIR}"
    "${MICROPY_DIR}/lib/oofatfs"
    "${MICROPY_PORT_DIR}"
    "${MICROPY_BOARD_DIR}"
    "${PYCLOCK_01STUDIO_DIR}"
    "${PYCLOCK_PICTURE_DIR}"
)
