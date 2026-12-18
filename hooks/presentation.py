# SPDX-License-Identifier: MIT
"""GC6E01 revision 0 display hooks for the function-native build."""
from native_hook_codegen import wrap_bodies


def projection(body, register):
    # GXSetProjection and GXSetProjectionv keep a readable copy in GXData.
    # Only change the horizontal focal length sent to XF. Leave the cached
    # matrix, orthographic passes and screen fades intact.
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


def visibility_projection(body):
    # GSboundIsVisible projects both object corners through gfxWorldToScreen.
    # Match the perspective scale at the local GXProject copy, keeping depth,
    # vertical bounds, flare placement and the shared camera matrix unchanged.
    store = """    { u32 ea = r[1] + 0x00000030u;
    dr_native_memory_write(cpu,mem,ea,4,dr_native_float32_bits(f[3].lane[0]),true, work);"""
    if body.count(store) != 1:
        raise ValueError("Missing or ambiguous visibility focal length")
    return body.replace(store, """    { u32 ea = r[1] + 0x00000030u;
    const u32 caller = dr_native_memory_read(cpu,mem,r[1]+0x64u,4,true,work);
    const bool bounds = caller == DR_NATIVE_GUEST_PC(0x801911ECu) ||
                        caller == DR_NATIVE_GUEST_PC(0x801911FCu);
    const float aspect = bounds ? dr_native_ui_view_pixel_aspect(640,480) : 1.f;
    const double focal = aspect > 1.f ? f[3].lane[0]/aspect : f[3].lane[0];
    dr_native_memory_write(cpu,mem,ea,4,dr_native_float32_bits(focal),true, work);""")


def after_dol(directory, profile, options):
    # A text or sprite helper called from an anchored panel must keep the
    # parent transform. Standalone helpers still use the centered canvas.
    begin = """    const float aspect = dr_native_ui_view_pixel_aspect(640,480);
    const u32 view = dr_native_ui_view_begin_default(cpu,aspect > 1.f ? aspect : 1.f,0.f);"""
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
    }
    hooks = {address: (begin, end) for address in views}
    hooks["0x80108C14"] = (begin, end)  # winSpriteDraw
    # GSgfx records the sprite camera before it plays the command buffer.
    # Offset the render origin used to build that camera, leaving the menu
    # coordinates and input untouched. menuDaemon holds its window in r28.
    # winSpriteDraw holds it in r25 and its callback sprite in r26, then
    # restores the window origin. Other origins, including the reset, pass through.
    hooks["0x800FE6D0"] = ("""    const u32 original_x = cpu->gpr[3];
    const bool menu = cpu->lr == DR_NATIVE_GUEST_PC(0x80102E0Cu);
    const bool callback = cpu->lr == DR_NATIVE_GUEST_PC(0x80108CDCu);
    const bool restore = cpu->lr == DR_NATIVE_GUEST_PC(0x80108D00u);
    const float aspect = dr_native_ui_view_pixel_aspect(640,480);
    if (aspect > 1.f && (menu || callback || restore)) {
        const u32 context = cpu->nonvolatile_gpr[(menu ? 28 : 25) - 14];
        const u32 window = dr_native_memory_read(cpu,mem,context+4u,4,true,cpu->work);
        int anchor = 0;
        switch (window) {
        case 0x47: case 0x48: case 0x4a:  /* player status */
        case 0xf1: case 0xf2:             /* player party markers */
        case 0x4b: case 0x4c: case 0x50:  /* commands, moves and battle window */
            anchor = -1;
            break;
        case 0x41: case 0x109:            /* field menu, both layouts */
        case 0x45: case 0x46: case 0x49:  /* opponent status */
        case 0xf3: case 0xf4:             /* opponent party markers */
            anchor = 1;
            break;
        case 0xff: {                      /* one target cursor per battler */
            /* The callback selects visibility. Its texture follows the camera reset. */
            if (!restore) break;
            const u32 item = dr_native_memory_read(cpu,mem,cpu->nonvolatile_gpr[26-14]+6u,2,true,cpu->work);
            if (item == 0x1258 || item == 0x1259) anchor = -1;
            if (item == 0x125a || item == 0x125b) anchor = 1;
            break;
        }
        }
        /* 608 visible sprite units across the native camera. */
        const int extra = (int)(304.f * (aspect - 1.f) + .5f);
        cpu->gpr[3] = original_x + (u32)(anchor * extra);
    }""", "cpu->gpr[3] = original_x;")
    # THPGXYuv2RgbDraw is prerecorded 4:3 artwork, including the intro.
    hooks["0x801E1E1C"] = (begin.replace("begin_default", "begin") + """
    if (aspect > 1.f) dr_native_ui_view_artwork(1.f/aspect);""", end)
    # Only the SIProbe inside cardeWaitMessage's connection loop. Its first
    # probe has already sampled the initial state. r31 is set once a socket
    # has been seen without a GBA. Repeated requests must see a fresh edge.
    hooks["0x800D0F44"] = ("""    if (cpu->lr == DR_NATIVE_GUEST_PC(0x80087C08u) &&
        dr_native_gba_power(cpu,cpu->gpr[3],cpu->nonvolatile_gpr[31-14] != 0)) {
        /* Four GBAs: the last controller no longer supplies PAD interrupts.
         * Release its channel through the SDK before SIProbe reads the type. */
        extern void dr_native_800D0464(DrNativeCpu*, u8*); /* SIDisablePolling */
        const u32 port=cpu->gpr[3], caller=cpu->lr;
        /* With no PAD left, inputPadCallback cannot publish the last
         * removal. Invalidate only the matching connected GSinput entry
         * and its PADStatus sample. mainPadPollTask will then keep polling
         * the GBA. The game still validates its own link and party. */
        const u32 pad=0x80401C10u + port*0x6Cu;
        if (dr_native_memory_read(cpu,mem,pad,4,true,cpu->work)==port+1 &&
            dr_native_memory_read(cpu,mem,pad+0x0Cu,4,true,cpu->work)==0) {
            dr_native_memory_write(cpu,mem,pad+0x0Cu,4,3,true,cpu->work);
            for (u32 i=0; i<12; i+=4)
                dr_native_memory_write(cpu,mem,pad+0x18u+i,4,0,true,cpu->work);
        }
        cpu->gpr[3]=0x80000000u >> port;
        dr_native_800D0464(cpu,mem);
        if(cpu->resume)return;
        cpu->gpr[3]=port;
        cpu->lr=caller;
    }""", "")
    wrap_bodies(directory, hooks)
    targets = {"800BD2E0": 4, "800BD394": 7, "800D2F34": None}
    found = set()
    for path in directory.glob("native_[0-9]*.c"):
        text = path.read_text(encoding="utf-8")
        changed = "dr_native_ui_view_pixel_aspect(" in text
        if "dr_native_gba_power(" in text:
            text = '#include "gcnllr/native_gba.h"\n' + text
            changed = True
        for address, register in targets.items():
            header = f"static void dr_native_body_{address}(DrNativeCpu* cpu, u8* mem) {{"
            if header not in text:
                continue
            if address in found or text.count(header) != 1:
                raise ValueError("Duplicate projection function " + address)
            start = text.index(header)
            stop = text.index("\n}\n", start)
            body = text[start:stop]
            adjusted = visibility_projection(body) if register is None else projection(body, register)
            text = text[:start] + adjusted + text[stop:]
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
