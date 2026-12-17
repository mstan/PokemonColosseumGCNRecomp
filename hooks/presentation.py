# SPDX-License-Identifier: MIT
"""GC6E01 revision 0 display hooks for the function-native build."""
from native_hook_codegen import wrap_bodies


def projection(body, register):
    # GXSetProjection and GXSetProjectionv keep a readable copy in GXData.
    # Only change the horizontal focal length sent to XF. Leave the cached
    # matrix, CPU projection, orthographic passes and screen fades intact.
    load = f"    {{ u32 ea = r[{register}] + 0x00000424u;\n    f[0].lane[1] ="
    fifo = "    { u32 ea = r[5] + 0xFFFF8000u;\n"
    store = "    dr_native_memory_write(cpu,mem,ea,4,dr_native_float32_bits(f[0].lane[0]),true, work);"
    if body.count(load) != 1:
        raise ValueError("Missing or ambiguous GX projection load")
    start = body.index(load)
    end = body.index(f"    {{ u32 ea = r[{register}] + 0x00000428u;", start)
    block = body[start:end]
    if block.count(fifo + store) != 1:
        raise ValueError("Unexpected GX projection FIFO sequence")
    # HSD_CObjSetCurrent uses a separate GX call in render pass 3. Its
    # square shadow texture and border quads share the original frustum.
    adjust = f"""    const float aspect = dr_native_ui_view_pixel_aspect(640,480);
    const bool shadow = cpu->lr == DR_NATIVE_GUEST_PC(0x80195BE4u);
    const bool wide = !shadow && aspect > 1.f && dr_native_memory_read(cpu,mem,r[{register}]+0x420u,4,true,work)==0;
    const double focal = wide ? f[0].lane[0]/aspect : f[0].lane[0];
"""
    block = block.replace(fifo + store, fifo + adjust + store.replace("f[0].lane[0]", "focal"))
    return body[:start] + block + body[end:]


def after_dol(directory, profile, options):
    # Native views are absolute, so a text draw nested in a panel has the
    # same width and scissor as the surrounding panel.
    begin = """    const float aspect = dr_native_ui_view_pixel_aspect(640,480);
    const u32 view = dr_native_ui_view_begin(cpu,aspect > 1.f ? aspect : 1.f,0.f);"""
    end = "dr_native_ui_view_end(cpu,view);"
    views = {
        "0x8001DACC": "spriteDrawBlendTexture",
        "0x8001E4B4": "menuDrawRect",
        "0x8001E58C": "menuDrawRectOutline",
        "0x8001E644": "windowDrawFrame",
        "0x8001EA98": "windowDrawPanel",
        "0x8001F304": "titleMenuDraw",
        "0x800FC7E0": "msgTaskDraw",
        "0x801058CC": "winMsgDraw",
        "0x80108580": "winSpriteDrawTexture",
        "0x80108C14": "winSpriteDraw",
    }
    hooks = {address: (begin, end) for address in views}
    # THPGXYuv2RgbDraw is prerecorded 4:3 artwork, including the intro.
    hooks["0x801E1E1C"] = (begin + """
    if (aspect > 1.f) dr_native_ui_view_artwork(1.f/aspect);""", end)
    wrap_bodies(directory, hooks)
    targets = {"800BD2E0": 4, "800BD394": 7}
    found = set()
    for path in directory.glob("native_[0-9]*.c"):
        text = path.read_text(encoding="utf-8")
        changed = "dr_native_ui_view_begin(" in text
        for address, register in targets.items():
            header = f"static void dr_native_body_{address}(DrNativeCpu* cpu, u8* mem) {{"
            if header not in text:
                continue
            if address in found or text.count(header) != 1:
                raise ValueError("Duplicate projection function " + address)
            start = text.index(header)
            stop = text.index("\n}\n", start)
            text = text[:start] + projection(text[start:stop], register) + text[stop:]
            found.add(address)
            changed = True
        if changed:
            path.write_text('#include "gcnllr/native_ui_view.h"\n' + text,
                            encoding="utf-8", newline="\n")
    if found != targets.keys():
        raise ValueError("Missing projection functions " + str(targets.keys() - found))


def after_rel(directory, rel, profile):
    # Modules use the main executable's GX and window functions.
    pass
