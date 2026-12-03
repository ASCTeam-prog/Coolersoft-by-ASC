#include <FastLED.h>

#define LED_PIN     6          
#define FAN_PIN     9          // Ультразвуковой ШИМ 25 кГц
#define NUM_LEDS    12         // ПЕРЕНАСТРОЕНО НА 12 СВЕТОДИОДОВ
#define LED_TYPE    WS2812B
#define COLOR_ORDER GRB

CRGB leds[NUM_LEDS];

uint8_t currentMode = 2;       
uint8_t maxBrightness = 240;   
uint8_t effectSpeed = 12;      
CRGB solidColor = CRGB(0, 255, 255); 

uint8_t gHue = 0;              
unsigned long lastUpdate = 0;  
String inputBuffer = "";       

void setup() {
  Serial.begin(115200);        
  
  // Аппаратная настройка бесшумного ШИМ 25 кГц
  pinMode(FAN_PIN, OUTPUT);
  TCCR1A = _BV(COM1A1) | _BV(WGM11);            
  TCCR1B = _BV(WGM13) | _BV(CS10);             
  ICR1 = 320;                                  
  OCR1A = 80;                                 
  
  FastLED.addLeds<LED_TYPE, LED_PIN, COLOR_ORDER>(leds, NUM_LEDS).setCorrection(0xFFFFFF);
  FastLED.setBrightness(maxBrightness);
  FastLED.clear();
  FastLED.show();
}

void loop() {
  readSerialAsync(); 

  // Эффекты работают от 0 до 69. М70 — это Paint
  if (currentMode < 70) { 
    if (millis() - lastUpdate > effectSpeed) {
      lastUpdate = millis();
      runEffectDispatcher();
      gHue++; 
      FastLED.show();
    }
  }
}

void readSerialAsync() {
  while (Serial.available() > 0) {
    char c = Serial.read();
    if (c == '\n') {
      inputBuffer.trim();
      parseCommand(inputBuffer);
      inputBuffer = ""; 
    } else if (c != '\r') {
      inputBuffer += c;
    }
  }
}

void parseCommand(String command) {
  if (command.length() == 0) return;
  char type = command.charAt(0);

  if (type == 'M') {
    currentMode = command.substring(1).toInt();
    if (currentMode == 70) { // Paint теперь на M70
      FastLED.clear();
      FastLED.show();
    }
  } 
  else if (type == 'B') {
    maxBrightness = command.substring(1).toInt();
    FastLED.setBrightness(maxBrightness);
    FastLED.show();
  } 
  else if (type == 'S') {
    effectSpeed = command.substring(1).toInt();
  } 
  else if (type == 'F') {
    int pwm_8bit = command.substring(1).toInt();
    if (pwm_8bit == 0) {
      OCR1A = 0; 
    } else {
      int safe_pwm = map(pwm_8bit, 1, 255, 65, 255); // Защита от подгазовки
      OCR1A = map(safe_pwm, 0, 255, 0, 320); 
    }
  }
  else if (type == 'C') {
    int comma1 = command.indexOf(',', 1);
    int comma2 = command.indexOf(',', comma1 + 1);
    if (comma1 > 0 && comma2 > 0) {
      int r = command.substring(1, comma1).toInt();
      int g = command.substring(comma1 + 1, comma2).toInt();
      int b = command.substring(comma2 + 1).toInt();
      solidColor = CRGB(r, g, b);
    }
  }
  else if (type == 'P') {
    int comma1 = command.indexOf(',', 1);
    int comma2 = command.indexOf(',', comma1 + 1);
    int comma3 = command.indexOf(',', comma2 + 1);
    
    if (comma1 > 0 && comma2 > 0 && comma3 > 0) {
      int idx = command.substring(1, comma1).toInt();
      int r = command.substring(comma1 + 1, comma2).toInt();
      int g = command.substring(comma2 + 1, comma3).toInt();
      int b = command.substring(comma3 + 1).toInt();
      
      if (idx >= 0 && idx < NUM_LEDS) {
        leds[idx] = CRGB(r, g, b);
        FastLED.show(); 
      }
    }
  }
}

// ==========================================
// ДИСПЕТЧЕР НА 70 РЕЖИМОВ (0 - 69)
// ==========================================
void runEffectDispatcher() {
  switch (currentMode) {
    // Твои старые 30 режимов
    case 0:  effectSolid(); break;
    case 1:  effectBreathing(); break;
    case 2:  effectRainbow(); break;
    case 3:  effectFire2012(); break;
    case 4:  effectOldFire(); break;
    case 5:  effectChaos(); break;
    case 6:  effectConfetti(); break;
    case 7:  effectJuggle(); break;
    case 8:  effectMatrix(); break;
    case 9:  effectCyberpunk(); break;
    case 10: effectMeteor(); break;
    case 11: effectRainbowPalette(); break;
    case 12: effectPolice(); break;
    case 13: effectStrobe(); break;
    case 14: effectTwinkle(); break;
    case 15: effectColorWave(); break;
    case 16: effectOcean(); break;
    case 17: effectPlasma(); break;
    case 18: effectForest(); break;
    case 19: effectIceAndFire(); break;
    case 20: effectDnaSpiral(); break;
    case 21: effectHeartbeat(); break;
    case 22: effectRgbCycle(); break;
    case 23: effectToxicSpill(); break;
    case 24: effectCandyCane(); break;
    case 25: effectCyberGlitch(); break;
    case 26: effectSparkler(); break;
    case 27: effectNeonDrive(); break;
    case 28: effectAurora(); break;
    case 29: effectTheaterChase(); break;

    // Новые расширенные 40 режимов
    case 30: effectCyberPulse(); break;
    case 31: effectLightning(); break;
    case 32: effectLavaFlow(); break;
    case 33: effectGlitchMatrix(); break;
    case 34: effectRadiation(); break;
    case 35: effectNeonGrid(); break;
    case 36: effectQuantumFoam(); break;
    case 37: effectToxicVapor(); break;
    case 38: effectSynthwave(); break;
    case 39: effectIceCrystals(); break;
    case 40: effectPlasmaStorm(); break;
    case 41: effectEmeraldFire(); break;
    case 42: effectSolarFlare(); break;
    case 43: effectDeepSpace(); break;
    case 44: effectHyperspace(); break;
    case 45: effectSteampunk(); break;
    case 46: effectGhostGlow(); break;
    case 47: effectAcidRain(); break;
    case 48: effectXenomorph(); break;
    case 49: effectOverdrive(); break;
    case 50: effectVoidPulse(); break;
    case 51: effectBlasterShot(); break;
    case 52: effectNuclearWaste(); break;
    case 53: effectSakuraDrift(); break;
    case 54: effectAmberWaves(); break;
    case 55: effectIceShield(); break;
    case 56: effectMagmaShell(); break;
    case 57: effectNebulaWarp(); break;
    case 58: effectCopperSparks(); break;
    case 59: effectBiohazard(); break;
    case 60: effectStardust(); break;
    case 61: effectGlitchSky(); break;
    case 62: effectFrostBite(); break;
    case 63: effectRetroArcade(); break;
    case 64: effectToxicSludge(); break;
    case 65: effectWarpDrive(); break;
    case 66: effectHorizonSun(); break;
    case 67: effectTeslaCoil(); break;
    case 68: effectDarkMatter(); break;
    case 69: effectCyberAlert(); break;
  }
}

// ==========================================
// КОД НОВЫХ ЭФФЕКТОВ (ПОЛНОРАЗВЕРНУТЫЙ)
// ==========================================

void effectCyberPulse() {
  int p = beatsin8(20, 0, NUM_LEDS - 1);
  fadeToBlackBy(leds, NUM_LEDS, 40);
  leds[p] = CRGB::Cyan;
  leds[(p + NUM_LEDS / 2) % NUM_LEDS] = CRGB::Magenta;
}

void effectLightning() {
  fadeToBlackBy(leds, NUM_LEDS, 60);
  if (random8(100) > 96) {
    fill_solid(leds, NUM_LEDS, CRGB::SkyBlue);
  }
}

void effectLavaFlow() {
  for (int i = 0; i < NUM_LEDS; i++) {
    leds[i] = CHSV(scale8(sin8(gHue + i * 15), 18), 255, 255);
  }
}

void effectGlitchMatrix() {
  fadeToBlackBy(leds, NUM_LEDS, 30);
  if (random8(10) > 8) {
    leds[random16(NUM_LEDS)] = CRGB::Green;
  }
  if (random8(100) > 96) {
    fill_solid(leds, NUM_LEDS, CRGB::Black);
  }
}

void effectRadiation() {
  fadeToBlackBy(leds, NUM_LEDS, 15);
  if (random8(100) > 90) {
    leds[random16(NUM_LEDS)] = CRGB::Lime;
  }
}

void effectNeonGrid() {
  for (int i = 0; i < NUM_LEDS; i++) {
    leds[i] = (i % 3 == (gHue / 15) % 3) ? solidColor : CRGB::Black;
  }
}

void effectQuantumFoam() {
  for (int i = 0; i < NUM_LEDS; i++) {
    leds[i] = CHSV(gHue + i * 5, 200, random8(60, 255));
  }
}

void effectToxicVapor() {
  for (int i = 0; i < NUM_LEDS; i++) {
    leds[i] = CRGB(0, beatsin8(12, 40, 220, 0, i * 20), beatsin8(8, 20, 110, 0, i * 10));
  }
}

void effectSynthwave() {
  for (int i = 0; i < NUM_LEDS; i++) {
    leds[i] = CHSV(map(sin8(gHue + i * 12), 0, 255, 190, 242), 255, 230);
  }
}

void effectIceCrystals() {
  fadeToBlackBy(leds, NUM_LEDS, 15);
  if (random8(100) > 88) {
    leds[random16(NUM_LEDS)] = CRGB(140, 210, 255);
  }
}

void effectPlasmaStorm() {
  for (int i = 0; i < NUM_LEDS; i++) {
    uint8_t h = sin8(gHue + i * 10) / 2 + cos8(gHue * 2) / 2;
    leds[i] = CHSV(h, 255, 255);
  }
}

void effectEmeraldFire() {
  for (int i = 0; i < NUM_LEDS; i++) {
    leds[i] = CRGB(0, random8(110, 255), random8(0, 40));
  }
}

void effectSolarFlare() {
  fadeToBlackBy(leds, NUM_LEDS, 25);
  int p = random16(NUM_LEDS);
  leds[p] = CRGB(255, random8(50, 140), 0);
}

void effectDeepSpace() {
  fadeToBlackBy(leds, NUM_LEDS, 8);
  if (random8(100) > 94) {
    leds[random16(NUM_LEDS)] = CRGB::DarkBlue;
  }
}

void effectHyperspace() {
  fadeToBlackBy(leds, NUM_LEDS, 75);
  leds[gHue % NUM_LEDS] = CRGB::White;
  leds[(gHue + 2) % NUM_LEDS] = solidColor;
}

void effectSteampunk() {
  for (int i = 0; i < NUM_LEDS; i++) {
    leds[i] = CRGB(random8(90, 170), random8(35, 75), 0);
  }
}

void effectGhostGlow() {
  int b = beatsin8(11, 15, 170);
  fill_solid(leds, NUM_LEDS, CRGB(0, b, b / 2));
}

void effectAcidRain() {
  fadeToBlackBy(leds, NUM_LEDS, 35);
  if (random8(10) > 7) {
    leds[random16(NUM_LEDS)] = CRGB(90, 255, 0);
  }
}

void effectXenomorph() {
  for (int i = 0; i < NUM_LEDS; i++) {
    leds[i] = CHSV(102, 255, beatsin8(14, 25, 255, 0, i * 15));
  }
}

void effectOverdrive() {
  fill_solid(leds, NUM_LEDS, (gHue % 4 < 2) ? solidColor : CRGB::Black);
}

void effectVoidPulse() {
  int val = beatsin8(8, 10, 160);
  fill_solid(leds, NUM_LEDS, CHSV(195, 255, val));
}

void effectBlasterShot() {
  fadeToBlackBy(leds, NUM_LEDS, 90);
  int pos = (gHue * 2) % NUM_LEDS;
  leds[pos] = CRGB::White;
  leds[(pos + 1) % NUM_LEDS] = CRGB::Cyan;
}

void effectNuclearWaste() {
  fadeToBlackBy(leds, NUM_LEDS, 20);
  for (int i = 0; i < NUM_LEDS; i++) {
    if (random8(100) > 95) leds[i] = CRGB::Yellow;
    else leds[i] |= CRGB(0, 45, 0);
  }
}

void effectSakuraDrift() {
  for (int i = 0; i < NUM_LEDS; i++) {
    uint8_t wave = beatsin8(7, 80, 240, 0, i * 20);
    leds[i] = CRGB(wave, wave / 2, wave / 2);
  }
}

void effectAmberWaves() {
  for (int i = 0; i < NUM_LEDS; i++) {
    int g = beatsin8(10, 40, 110, 0, i * 25);
    leds[i] = CRGB(220, g, 0);
  }
}

void effectIceShield() {
  fadeToBlackBy(leds, NUM_LEDS, 10);
  for (int i = 0; i < NUM_LEDS; i++) {
    leds[i] |= CRGB(0, 10, 40);
  }
  if (random8(100) > 93) {
    leds[random16(NUM_LEDS)] = CRGB(100, 200, 255);
  }
}

void effectMagmaShell() {
  fadeToBlackBy(leds, NUM_LEDS, 30);
  for (int i = 0; i < NUM_LEDS; i++) {
    leds[i] |= CRGB(30, 0, 0);
  }
  if (random8(100) > 85) {
    leds[random16(NUM_LEDS)] = CRGB(255, 90, 0);
  }
}

void effectNebulaWarp() {
  for (int i = 0; i < NUM_LEDS; i++) {
    uint8_t h = beatsin8(6, 170, 230, 0, i * 15);
    leds[i] = CHSV(h, 240, 200);
  }
}

void effectCopperSparks() {
  fadeToBlackBy(leds, NUM_LEDS, 60);
  if (random8(100) > 80) {
    leds[random16(NUM_LEDS)] = CRGB(200, 80, 20);
  }
}

void effectBiohazard() {
  int hz = beatsin8(25, 0, 1);
  fill_solid(leds, NUM_LEDS, hz ? CRGB(120, 255, 0) : CRGB(200, 180, 0));
}

void effectStardust() {
  fadeToBlackBy(leds, NUM_LEDS, 12);
  if (random8(100) > 90) {
    leds[random16(NUM_LEDS)] = CRGB(200, 220, 255);
  }
}

void effectGlitchSky() {
  if (random8(100) > 75) {
    leds[random16(NUM_LEDS)] = (random8(100) > 50) ? CRGB::Magenta : CRGB::Cyan;
  } else {
    fadeToBlackBy(leds, NUM_LEDS, 40);
  }
}

void effectFrostBite() {
  int pulse = beatsin8(9, 30, 150);
  for (int i = 0; i < NUM_LEDS; i++) {
    leds[i] = CRGB(0, pulse, pulse + 40);
  }
}

void effectRetroArcade() {
  int t = (gHue / 12) % 4;
  CRGB arcColor = CRGB::Red;
  if (t == 1) arcColor = CRGB::Blue;
  if (t == 2) arcColor = CRGB::Green;
  if (t == 3) arcColor = CRGB::Yellow;
  fill_solid(leds, NUM_LEDS, arcColor);
}

void effectToxicSludge() {
  for (int i = 0; i < NUM_LEDS; i++) {
    leds[i] = CRGB(0, random8(40, 130), 0);
  }
  if (random8(100) > 92) {
    leds[random16(NUM_LEDS)] = CRGB::Lime;
  }
}

void effectWarpDrive() {
  uint8_t speedRun = beatsin8(35, 1, 10);
  fill_rainbow(leds, NUM_LEDS, gHue * speedRun, 255 / NUM_LEDS);
}

void effectHorizonSun() {
  for (int i = 0; i < NUM_LEDS; i++) {
    int blendVal = beatsin8(8, 0, 255, 0, i * 20);
    leds[i] = blend(CRGB(255, 0, 0), CRGB(255, 210, 0), blendVal);
  }
}

void effectTeslaCoil() {
  fadeToBlackBy(leds, NUM_LEDS, 50);
  if (random8(100) > 85) {
    int p = random16(NUM_LEDS);
    leds[p] = CRGB::White;
    leds[(p + 1) % NUM_LEDS] = CRGB::Blue;
  }
}

void effectDarkMatter() {
  fadeToBlackBy(leds, NUM_LEDS, 70);
  int tracker = (gHue / 4) % NUM_LEDS;
  leds[tracker] = CRGB(100, 0, 180);
}

void effectCyberAlert() {
  int toggle = (gHue / 10) % 2;
  fill_solid(leds, NUM_LEDS, toggle ? CRGB::Cyan : CRGB::Magenta);
}

// --- КОНЕЦ СВЕЖИХ ЭФФЕКТОВ ---
// (Ниже допиши свои функции от effectSolid() до effectTheaterChase() включительно)
// ==========================================
// БАЗА ЭФФЕКТОВ (РЕЖИМЫ 0 - 29)
// ==========================================

// M0: Статический кастомный цвет
void effectSolid() {
  fill_solid(leds, NUM_LEDS, solidColor);
}

// M1: Дыхание кастомным цветом
void effectBreathing() {
  int breath = beatsin8(15, 30, 255);
  fill_solid(leds, NUM_LEDS, solidColor);
  fadeToBlackBy(leds, NUM_LEDS, 255 - breath);
}

// M2: Бегущая радуга по кругу
void effectRainbow() {
  fill_rainbow(leds, NUM_LEDS, gHue, 255 / NUM_LEDS);
}

// M3: Огонь Fire2012 с искрами
void effectFire2012() {
  static byte heat[NUM_LEDS];
  for(int i = 0; i < NUM_LEDS; i++) heat[i] = qsub8(heat[i], random8(0, ((55 * 10) / NUM_LEDS) + 2));
  for(int k = NUM_LEDS - 1; k >= 2; k--) heat[k] = (heat[k - 1] + heat[k - 2] + heat[k - 2] ) / 3;
  if(random8() < 120) { int y = random8(7); heat[y] = qadd8(heat[y], random8(160, 255)); }
  for(int j = 0; j < NUM_LEDS; j++) leds[j] = HeatColor(heat[j]);
}

// M4: Старый бегущий «Дышащий» огонь (Мягкий, без белого)
void effectOldFire() {
  for (int i = 0; i < NUM_LEDS; i++) {
    leds[i] = CHSV(random8(0, 22), 255, random8(80, 255));
  }
}

// M5: Хаос / Искры в туннеле бесконечности
void effectChaos() {
  fadeToBlackBy(leds, NUM_LEDS, 25);
  leds[random16(NUM_LEDS)] += CHSV(gHue + random8(64), 220, 255);
}

// M6: Конфетти кастомного цвета
void effectConfetti() {
  fadeToBlackBy(leds, NUM_LEDS, 12);
  if(random8() < 80) leds[random16(NUM_LEDS)] += solidColor;
}

// M7: Жонглирование (Сложные переплетения)
void effectJuggle() {
  fadeToBlackBy(leds, NUM_LEDS, 20);
  byte dothue = 0;
  for(int i = 0; i < 4; i++) {
    leds[beatsin16(i+7, 0, NUM_LEDS-1)] |= CHSV(dothue, 220, 255);
    dothue += 32;
  }
}

// M8: Цифровая Матрица кастомного оттенка
void effectMatrix() {
  fadeToBlackBy(leds, NUM_LEDS, 45);
  if (random8(10) > 7) leds[random16(NUM_LEDS)] = solidColor;
}

// M9: Киберпанк (Неоновые вспышки Розовый/Циан)
void effectCyberpunk() {
  fadeToBlackBy(leds, NUM_LEDS, 35);
  if (random8(100) > 85) {
    leds[random16(NUM_LEDS)] = (random8() > 128) ? CRGB::DeepPink : CRGB::Cyan;
  }
}

// M10: Бегущий метеор с хвостом
void effectMeteor() {
  fadeToBlackBy(leds, NUM_LEDS, 55);
  int pos = beatsin16(12, 0, NUM_LEDS-1);
  leds[pos] = solidColor;
}

// M11: Плавная Радужная Палитра (Весь кулер синхронно меняет цвет)
void effectRainbowPalette() {
  fill_solid(leds, NUM_LEDS, CHSV(gHue, 255, 255));
}

// M12: Полицейская мигалка (Красно-синие сектора)
void effectPolice() {
  int phase = beatsin8(40, 0, 1);
  for(int i = 0; i < NUM_LEDS; i++) {
    if (i < NUM_LEDS/2) leds[i] = phase ? CRGB::Red : CRGB::Black;
    else leds[i] = phase ? CRGB::Black : CRGB::Blue;
  }
}

// M13: Жесткий Стробоскоп кастомного цвета
void effectStrobe() {
  static bool toggle = false;
  toggle = !toggle;
  fill_solid(leds, NUM_LEDS, toggle ? solidColor : CRGB::Black);
}

// M14: Мерцающие звезды (Нежное затухание)
void effectTwinkle() {
  fadeToBlackBy(leds, NUM_LEDS, 10);
  if(random8() < 40) {
    leds[random16(NUM_LEDS)] = CRGB(random8(50,255), random8(50,255), random8(50,255));
  }
}

// M15: Волна яркости кастомного цвета
void effectColorWave() {
  for(int i = 0; i < NUM_LEDS; i++) {
    int wave = beatsin8(10, 20, 255, 0, i * (255 / NUM_LEDS));
    leds[i] = solidColor;
    leds[i].nscale8(wave);
  }
}

// M16: Океанская бездна (Мягкие глубокие сине-зеленые тона)
void effectOcean() {
  for (int i = 0; i < NUM_LEDS; i++) {
    uint8_t colorIndex = sin8(gHue + i * 8);
    leds[i] = CRGB(0, colorIndex / 2, colorIndex);
  }
}

// M17: Кислотная Плазма
void effectPlasma() {
  for (int i = 0; i < NUM_LEDS; i++) {
    uint8_t value = sin8(gHue + i * 15) + cos8(gHue * 2 + i * 10);
    leds[i] = CHSV(value, 255, 255);
  }
}

// M18: Лесной бриз (Органический зеленый и золотой)
void effectForest() {
  for (int i = 0; i < NUM_LEDS; i++) {
    uint8_t index = sin8(gHue/2 + i * 12);
    leds[i] = CRGB(index / 3, index, 0);
  }
}

// M19: Лед и Пламя (Встречные контрастные оттенки)
void effectIceAndFire() {
  for(int i = 0; i < NUM_LEDS; i++) {
    leds[i] = (i % 2 == 0) ? CRGB(0, 180, 255) : CRGB(255, 60, 0);
  }
}

// M20: Спираль ДНК (Две точки бегают наперерез друг другу)
void effectDnaSpiral() {
  fadeToBlackBy(leds, NUM_LEDS, 40);
  leds[beatsin16(15, 0, NUM_LEDS-1)] += CRGB::Purple;
  leds[beatsin16(15, 0, NUM_LEDS-1, 0, 32768)] += CRGB::Green;
}

// M21: Сердцебиение (Анатомический двойной удар)
void effectHeartbeat() {
  int beat = beatsin8(12, 0, 255);
  int pulse = 0;
  if(beat > 200) pulse = map(beat, 200, 255, 50, 255);
  else if(beat > 100 && beat < 140) pulse = map(beat, 100, 140, 50, 180);
  fill_solid(leds, NUM_LEDS, CRGB(pulse, 0, pulse / 4));
}

// M22: Циклический перебор RGB (Чистая статика старых времен)
void effectRgbCycle() {
  uint8_t stage = (gHue / 50) % 3;
  if(stage == 0) fill_solid(leds, NUM_LEDS, CRGB::Red);
  else if(stage == 1) fill_solid(leds, NUM_LEDS, CRGB::Green);
  else fill_solid(leds, NUM_LEDS, CRGB::Blue);
}

// M23: Токсичные отходы (Ядовито-лаймовый и фиолетовый)
void effectToxicSpill() {
  fadeToBlackBy(leds, NUM_LEDS, 15);
  if(random8(10) > 7) leds[random16(NUM_LEDS)] = CRGB::LimeGreen;
  if(random8(10) > 8) leds[random16(NUM_LEDS)] = CRGB::DarkViolet;
}

// M24: Новогодний леденец (Бегущие полосы)
void effectCandyCane() {
  for(int i = 0; i < NUM_LEDS; i++) {
    leds[i] = ((i + (gHue / 4)) % 4 < 2) ? CRGB::Red : CRGB::White;
  }
}

// M25: Кибер-Глитч (Артефакты сломанного видеопроцессора)
void effectCyberGlitch() {
  if (random8(10) > 7) {
    leds[random16(NUM_LEDS)] = CHSV(random8(), random8(150,255), random8(100,255));
  }
  if (random8(100) > 92) FastLED.clear(); // Резкое падение картинки
}

// M26: Бенгальский огонь (Ослепительно белые искры с быстрым затуханием)
void effectSparkler() {
  fadeToBlackBy(leds, NUM_LEDS, 70);
  if(random8() < 120) leds[random16(NUM_LEDS)] = CRGB::White;
}

// M27: Неоновый Драйв (Циан и Маджента летят по кругу)
void effectNeonDrive() {
  fadeToBlackBy(leds, NUM_LEDS, 30);
  int p1 = (gHue / 2) % NUM_LEDS;
  int p2 = ((gHue / 2) + NUM_LEDS / 2) % NUM_LEDS;
  leds[p1] = CRGB::Magenta;
  leds[p2] = CRGB::Cyan;
}

// M28: Полярное Сияние (Невероятно плавные переливы зеленого, бирюзы и фиолетового)
void effectAurora() {
  for (int i = 0; i < NUM_LEDS; i++) {
    uint8_t hueShift = sin8(gHue / 2 + i * 5);
    leds[i] = CHSV(map(hueShift, 0, 255, 90, 180), 255, 200);
  }
}

// M29: Бегущие пиксели кастомного цвета (Театральный эффект)
void effectTheaterChase() {
  FastLED.clear();
  for (int i = 0; i < NUM_LEDS; i += 3) {
    int pos = (i + (gHue / 8)) % NUM_LEDS;
    leds[pos] = solidColor;
  }
}