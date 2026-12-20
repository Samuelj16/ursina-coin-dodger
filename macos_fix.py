"""macOS OpenGL 2.1 compatibility helper for Ursina 8.3.0.

On Apple Silicon / macOS, Cocoa defaults to OpenGL 2.1, which rejects Ursina's
default GLSL #version 130/140 shaders (causing a black window). This helper swaps
them for equivalent GLSL #version 120 shaders and initializes the UI lens film
size before the first resize event. No-op on Windows/Linux.
"""
import sys

UNLIT_120_V = '''#version 120
uniform mat4 p3d_ModelViewProjectionMatrix;
attribute vec4 p3d_Vertex;
attribute vec2 p3d_MultiTexCoord0;
attribute vec4 p3d_Color;
uniform vec2 texture_scale;
uniform vec2 texture_offset;
varying vec2 uvs;
varying vec4 vertex_color;
void main() {
    gl_Position = p3d_ModelViewProjectionMatrix * p3d_Vertex;
    uvs = (p3d_MultiTexCoord0 * texture_scale) + texture_offset;
    vertex_color = p3d_Color;
}
'''

UNLIT_120_F = '''#version 120
uniform sampler2D p3d_Texture0;
uniform vec4 p3d_ColorScale;
varying vec2 uvs;
varying vec4 vertex_color;
void main() {
    gl_FragColor = texture2D(p3d_Texture0, uvs) * p3d_ColorScale * vertex_color;
}
'''

TEXT_120_V = '''#version 120
uniform mat4 p3d_ModelViewProjectionMatrix;
attribute vec4 p3d_Vertex;
attribute vec2 p3d_MultiTexCoord0;
attribute vec4 p3d_Color;
varying vec2 uvs;
varying vec4 vertex_color;
void main() {
    gl_Position = p3d_ModelViewProjectionMatrix * p3d_Vertex;
    uvs = p3d_MultiTexCoord0;
    vertex_color = p3d_Color;
}
'''

TEXT_120_F = '''#version 120
uniform sampler2D p3d_Texture0;
uniform vec4 p3d_ColorScale;
varying vec2 uvs;
varying vec4 vertex_color;
void main() {
    float a = texture2D(p3d_Texture0, uvs).a;
    vec4 c = p3d_ColorScale * vertex_color;
    gl_FragColor = vec4(c.rgb, c.a * smoothstep(0.45, 0.55, a));
}
'''


def install_macos_shaders():
    if sys.platform != 'darwin':
        return
    from ursina import Entity
    from ursina.shaders.unlit_shader import unlit_shader
    from ursina.shaders.unlit_with_fog_shader import unlit_with_fog_shader
    from ursina.shaders.text_shader import text_shader

    for s in (unlit_shader, unlit_with_fog_shader):
        s.vertex = UNLIT_120_V
        s.fragment = UNLIT_120_F
        s.compile()
    text_shader.vertex = TEXT_120_V
    text_shader.fragment = TEXT_120_F
    text_shader.compile()
    Entity.default_shader = unlit_shader


def fix_macos_window():
    if sys.platform != 'darwin':
        return
    from ursina import camera, scene, window
    from ursina.shaders.unlit_shader import unlit_shader

    # Ensure the HUD orthographic lens is sized properly before any window resize
    camera.ui_lens.set_film_size(
        camera._ui_size * 0.5 * window.aspect_ratio,
        camera._ui_size * 0.5,
    )
    # Replace any legacy #version 130 shader cached on root nodes at import time
    for root in (scene, camera.ui):
        for node in root.find_all_matches('**'):
            sh = node.getShader()
            if sh and '130' in sh.getText(sh.ST_vertex):
                node.setShader(unlit_shader._shader)
