// Dibuja la esfera como una cáscara de yeso a la que un cilindro le abrió la
// ventana de Viviani. Por cada píxel se lanza un rayo y se pregunta, en orden:
// ¿toca la cara de afuera?, ¿cayó en el hueco?, ¿toca el canto?, ¿toca la cara
// de adentro? Todo con R = 1.
export const VERTICES = `attribute vec2 a; void main(){ gl_Position = vec4(a, 0., 1.); }`;
export const FRAGMENTOS = `
precision highp float;
uniform vec2 centro; uniform float escala; uniform mat3 M; uniform vec3 luz, claro, oscuro, sombraColor; uniform float fuerza;
float giro; // cambia en cada píxel para que la sombra no salga a bandas
const float GROSOR = .945; // radio interior de la cáscara

bool hueco(vec3 p){ vec2 q = p.xy - vec2(.5, 0.); return dot(q, q) < .25; }
// Distancia, desde adentro del cilindro, hasta su pared
float pared(vec3 p, vec3 d){
  vec2 q = p.xy - vec2(.5, 0.);
  float a = dot(d.xy, d.xy) + 1e-6, b = dot(q, d.xy), c = dot(q, q) - .25;
  return (-b + sqrt(max(b*b - a*c, 0.))) / a;
}
vec3 mueve(int i){ // rayos de luz un poco distintos: bordes de sombra suaves
  float k = float(i); float r = .06 * sqrt((k + .5) / 10.);
  return normalize(luz + r * vec3(cos(k*2.4 + giro), sin(k*2.4 + giro), 0.));
}
float solAdentro(vec3 q){ // ¿entra luz por la ventana hasta q?
  float s = 0.;
  for(int i = 0; i < 10; i++){ vec3 l = mueve(i); float b = dot(q, l);
    vec3 e = q + l * (-b + sqrt(max(b*b - dot(q,q) + 1., 0.)));
    if(hueco(e)) s += .1; }
  return s;
}
float solPiso(vec3 q){ // sombra de la esfera, con la luz que cruza la ventana
  float s = 0.;
  for(int i = 0; i < 10; i++){ vec3 l = mueve(i); float b = dot(q, l), d = b*b - dot(q,q) + 1.;
    if(d < 0.) s += .1;
    else { d = sqrt(d); if(hueco(q + l*(-b - d)) && hueco(q + l*(-b + d))) s += .1; } }
  return s;
}
vec4 piso(vec2 v){
  float s = (-1.0 - v.y * M[1].z) / M[2].z;
  vec3 q = M * vec3(v, s);
  float sombra = 1. - solPiso(q);
  float contacto = exp(-3.2 * length(q.xy)) * .5;
  return vec4(sombraColor, max(sombra * fuerza, contacto * sombra));
}
vec3 yeso(float luzRecibida){ return mix(oscuro, claro, luzRecibida); }

vec4 color(vec2 v){
  float r2 = dot(v, v);
  if(r2 >= 1.) return piso(v);
  vec3 f = M[2], d = -f;                       // f apunta hacia quien mira
  float z = sqrt(1. - r2);
  vec3 p = M * vec3(v, z);
  if(!hueco(p)){                               // cara de afuera
    float n = max(dot(p, luz), 0.);
    float borde = pow(1. - z, 3.);
    return vec4(yeso(clamp(.30 + .74*n - .16*borde, 0., 1.)), 1.);
  }
  float w = pared(p, d);
  float ri = GROSOR*GROSOR - r2;
  float hastaDentro = ri > 0. ? z - sqrt(ri) : 2.*z;
  if(w < hastaDentro){                         // canto cortado
    vec3 q = p + d*w; vec3 n = -normalize(vec3(q.xy - vec2(.5,0.), 0.));
    return vec4(yeso(.42 + .42*max(dot(n, luz), 0.)), 1.);
  }
  if(ri <= 0.) return piso(v);
  float zi = sqrt(ri); vec3 q = M * vec3(v, -zi);
  if(hueco(q)){                                // sale por la otra ventana
    if(pared(q, d) < z - zi) return vec4(yeso(.34), 1.);
    return piso(v);
  }
  float n = max(dot(-normalize(q), luz), 0.);
  float ambiente = .04 + .34*smoothstep(-.9, 1., dot(q, f) + .9*q.z + .5*q.x);
  return vec4(yeso(ambiente + .78*n*solAdentro(q)), 1.);
}
void main(){
  giro = 6.283 * fract(52.98 * fract(dot(gl_FragCoord.xy, vec2(.0671, .00584))));
  vec4 s = vec4(0.);
  for(int i = 0; i < 2; i++) for(int j = 0; j < 2; j++){
    giro += 1.57;
    vec4 c = color((gl_FragCoord.xy + (vec2(i, j) - .5)*.5 - centro) / escala);
    s += vec4(c.rgb * c.a, c.a) * .25;
  }
  gl_FragColor = s;
}`;
