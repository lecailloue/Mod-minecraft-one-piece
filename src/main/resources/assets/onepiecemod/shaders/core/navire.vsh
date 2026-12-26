#version 150

in vec3 Position;
in vec4 Color;
in vec2 UV0;
in ivec2 UV1;
in ivec2 UV2;
in vec3 Normal;

uniform sampler2D Sampler2;

uniform mat4 ModelViewMat;
uniform mat4 ProjMat;
// du bateau vers le monde, la camera au centre
uniform mat4 Place;
uniform int FogShape;
uniform vec3 Light0_Direction;
uniform vec3 Light1_Direction;

out float vertexDistance;
out vec4 vertexColor;
out vec4 lightMapColor;
out vec2 texCoord0;

void main() {
    vec3 at = (Place * vec4(Position, 1.0)).xyz;
    gl_Position = ProjMat * ModelViewMat * vec4(at, 1.0);

    vertexDistance = FogShape == 0 ? length(at) : max(length(at.xz), abs(at.y));
    vec3 normal = normalize(mat3(Place) * Normal);
    float shine = max(0.0, dot(Light0_Direction, normal)) + max(0.0, dot(Light1_Direction, normal));
    vertexColor = vec4(Color.rgb * min(1.0, shine * 0.6 + 0.4), Color.a);
    lightMapColor = texelFetch(Sampler2, UV2 / 16, 0);
    texCoord0 = UV0;
}
