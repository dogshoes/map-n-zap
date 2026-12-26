# add_type_library(<target> <source.odl> <output.tlb>)
#
# Compiles an ODL file into a type library alongside <target>'s other build
# products, and makes the result available to the target's resource script.
function(add_type_library target source output)
    set(input "${CMAKE_CURRENT_SOURCE_DIR}/${source}")
    set(tlb "${CMAKE_CURRENT_BINARY_DIR}/${output}")

    add_custom_command(
        OUTPUT "${tlb}"
        COMMAND midl /nologo /mktyplib203 /win32 /tlb "${output}" /h nul
                /I "${CMAKE_CURRENT_SOURCE_DIR}" "${input}"
        MAIN_DEPENDENCY "${input}"
        DEPENDS ${ARGN}
        WORKING_DIRECTORY "${CMAKE_CURRENT_BINARY_DIR}"
        COMMENT "Compiling type library ${output}"
        VERBATIM)

    target_sources(${target} PRIVATE "${input}" "${tlb}")
    target_include_directories(${target} PRIVATE "${CMAKE_CURRENT_BINARY_DIR}")
endfunction()
