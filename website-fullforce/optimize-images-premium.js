const sharp = require('sharp');
const fs = require('fs').promises;
const path = require('path');

// Configurações PREMIUM de otimização para landing page de academia
const CONFIG = {
  // Paleta de cores da marca (Full Force - laranja vibrante)
  brandColor: { r: 255, g: 107, b: 0 }, // #ff6b00

  // Tamanhos responsivos otimizados
  sizes: {
    desktop: 1920,
    tablet: 1024,
    mobile: 640
  },

  // Proporções para Hero Section
  heroAspectRatios: {
    standard: 16 / 9,    // 1920x1080 (standard widescreen)
    ultrawide: 21 / 9    // 1920x823 (cinema/ultrawide)
  },

  // Melhorias avançadas de imagem
  imageEnhancements: {
    // Remoção de ruído (denoise) - valores entre 1-100
    denoise: 3,

    // Brilho e cor
    brightness: 1.08,      // +8% de brilho (aumentado)
    saturation: 1.18,      // +18% de saturação (cores vibrantes)
    contrast: 1.18,        // +18% de contraste (músculos definidos)

    // Nitidez premium (sigma: quanto menor, mais agressivo)
    sharpness: {
      sigma: 1.5,          // Nitidez forte
      flat: 1.2,           // Proteção em áreas planas
      jagged: 2.0          // Definição de bordas
    },

    // Normalização de iluminação
    normalize: true,       // Equaliza histograma

    // Gamma para tons de pele saudáveis
    gamma: 1.1
  },

  // Qualidade de saída otimizada
  quality: {
    jpeg: 88,              // 88% = sweet spot (qualidade vs tamanho)
    webp: 84,              // WebP pode ser menor mantendo qualidade
    progressive: true,     // JPEG progressivo (carrega gradualmente)
    optimizeScans: true,   // Otimização adicional JPEG
    effort: 6              // WebP effort (0-6, maior = melhor compressão)
  },

  // DPI para web
  density: 72              // Standard web DPI
};

async function processImages() {
  const inputDir = path.join(__dirname, 'assets', 'temp-images');
  const outputDir = path.join(__dirname, 'assets', 'images-premium');

  try {
    // Criar diretório de saída se não existir
    await fs.mkdir(outputDir, { recursive: true });

    // Ler todas as imagens do diretório
    const files = await fs.readdir(inputDir);
    const imageFiles = files.filter(f =>
      f.toLowerCase().endsWith('.jpeg') ||
      f.toLowerCase().endsWith('.jpg') ||
      f.toLowerCase().endsWith('.webp') ||
      f.toLowerCase().endsWith('.png')
    );

    console.log(`\n🎨 PROCESSAMENTO PREMIUM DE IMAGENS`);
    console.log(`════════════════════════════════════════\n`);
    console.log(`📂 Entrada: ${imageFiles.length} imagens`);
    console.log(`📁 Saída: ${outputDir}\n`);

    let totalFilesGenerated = 0;

    for (let i = 0; i < imageFiles.length; i++) {
      const file = imageFiles[i];
      const inputPath = path.join(inputDir, file);

      // Gerar nome limpo para arquivo de saída
      const cleanName = `fullforce-${(i + 1).toString().padStart(2, '0')}`;

      console.log(`\n📸 [${i + 1}/${imageFiles.length}] ${file}`);
      console.log(`   → ${cleanName}`);

      // Ler imagem original
      let image = sharp(inputPath);
      const metadata = await image.metadata();

      console.log(`   📏 Original: ${metadata.width}x${metadata.height}px`);

      // Determinar tipo de imagem baseado em dimensões
      const isLandscape = metadata.width > metadata.height;
      const aspectRatio = metadata.width / metadata.height;

      // ═══════════════════════════════════════════════════════
      // PIPELINE DE MELHORIAS PREMIUM
      // ═══════════════════════════════════════════════════════

      // 1. Aplicar denoise (remoção de ruído/granulação)
      image = image.median(CONFIG.imageEnhancements.denoise);

      // 2. Normalizar iluminação (equalização de histograma)
      if (CONFIG.imageEnhancements.normalize) {
        image = image.normalize();
      }

      // 3. Ajustes de cor e brilho
      image = image.modulate({
        brightness: CONFIG.imageEnhancements.brightness,
        saturation: CONFIG.imageEnhancements.saturation
      });

      // 4. Ajuste de contraste (linear transform)
      const contrastMultiplier = CONFIG.imageEnhancements.contrast;
      const contrastOffset = -(128 * (contrastMultiplier - 1));
      image = image.linear(contrastMultiplier, contrastOffset);

      // 5. Ajuste de gamma (tons de pele saudáveis)
      image = image.gamma(CONFIG.imageEnhancements.gamma);

      // 6. Aplicar nitidez premium (sharpness)
      image = image.sharpen({
        sigma: CONFIG.imageEnhancements.sharpness.sigma,
        flat: CONFIG.imageEnhancements.sharpness.flat,
        jagged: CONFIG.imageEnhancements.sharpness.jagged
      });

      // 7. Definir DPI para web
      image = image.withMetadata({
        density: CONFIG.density
      });

      // ═══════════════════════════════════════════════════════
      // GERAR VERSÕES RESPONSIVAS
      // ═══════════════════════════════════════════════════════

      console.log(`   🔄 Gerando versões responsivas...`);

      for (const [sizeName, width] of Object.entries(CONFIG.sizes)) {
        // JPEG otimizado (alta compatibilidade)
        await image
          .clone()
          .resize(width, null, {
            fit: 'inside',
            withoutEnlargement: true,
            kernel: sharp.kernel.lanczos3  // Melhor algoritmo de resize
          })
          .jpeg({
            quality: CONFIG.quality.jpeg,
            progressive: CONFIG.quality.progressive,
            optimizeScans: CONFIG.quality.optimizeScans,
            mozjpeg: true  // Usar MozJPEG (melhor compressão)
          })
          .toFile(path.join(outputDir, `${cleanName}-${sizeName}.jpg`));

        // WebP otimizado (performance superior)
        await image
          .clone()
          .resize(width, null, {
            fit: 'inside',
            withoutEnlargement: true,
            kernel: sharp.kernel.lanczos3
          })
          .webp({
            quality: CONFIG.quality.webp,
            effort: CONFIG.quality.effort,
            smartSubsample: true
          })
          .toFile(path.join(outputDir, `${cleanName}-${sizeName}.webp`));

        totalFilesGenerated += 2;
      }

      // ═══════════════════════════════════════════════════════
      // GERAR VERSÕES HERO (apenas para imagens landscape)
      // ═══════════════════════════════════════════════════════

      if (isLandscape) {
        console.log(`   🎯 Gerando versões Hero (16:9 e 21:9)...`);

        // Hero 16:9 (Standard Widescreen - 1920x1080)
        const hero169Height = Math.round(1920 / CONFIG.heroAspectRatios.standard);

        await image
          .clone()
          .resize(1920, hero169Height, {
            fit: 'cover',
            position: 'center',
            kernel: sharp.kernel.lanczos3
          })
          .jpeg({
            quality: CONFIG.quality.jpeg,
            progressive: CONFIG.quality.progressive,
            mozjpeg: true
          })
          .toFile(path.join(outputDir, `${cleanName}-hero-16x9.jpg`));

        await image
          .clone()
          .resize(1920, hero169Height, {
            fit: 'cover',
            position: 'center',
            kernel: sharp.kernel.lanczos3
          })
          .webp({
            quality: CONFIG.quality.webp,
            effort: CONFIG.quality.effort
          })
          .toFile(path.join(outputDir, `${cleanName}-hero-16x9.webp`));

        // Hero 21:9 (Cinema/Ultrawide - 1920x823)
        const hero219Height = Math.round(1920 / CONFIG.heroAspectRatios.ultrawide);

        await image
          .clone()
          .resize(1920, hero219Height, {
            fit: 'cover',
            position: 'center',
            kernel: sharp.kernel.lanczos3
          })
          .jpeg({
            quality: CONFIG.quality.jpeg,
            progressive: CONFIG.quality.progressive,
            mozjpeg: true
          })
          .toFile(path.join(outputDir, `${cleanName}-hero-21x9.jpg`));

        await image
          .clone()
          .resize(1920, hero219Height, {
            fit: 'cover',
            position: 'center',
            kernel: sharp.kernel.lanczos3
          })
          .webp({
            quality: CONFIG.quality.webp,
            effort: CONFIG.quality.effort
          })
          .toFile(path.join(outputDir, `${cleanName}-hero-21x9.webp`));

        totalFilesGenerated += 4;
      }

      console.log(`   ✅ Processado com sucesso`);
    }

    // ═══════════════════════════════════════════════════════
    // SUMÁRIO FINAL
    // ═══════════════════════════════════════════════════════

    console.log(`\n\n🎉 PROCESSAMENTO CONCLUÍDO!`);
    console.log(`════════════════════════════════════════\n`);
    console.log(`📊 ESTATÍSTICAS:`);
    console.log(`   • Imagens originais: ${imageFiles.length}`);
    console.log(`   • Arquivos gerados: ${totalFilesGenerated}`);
    console.log(`   • Tamanhos: Desktop (1920px), Tablet (1024px), Mobile (640px)`);
    console.log(`   • Hero formats: 16:9 (1920x1080) + 21:9 (1920x823)`);
    console.log(`   • Formatos: JPG (compatibilidade) + WebP (performance)`);
    console.log(`\n💎 MELHORIAS APLICADAS:`);
    console.log(`   ✓ Remoção de ruído (denoise: ${CONFIG.imageEnhancements.denoise})`);
    console.log(`   ✓ Normalização de iluminação`);
    console.log(`   ✓ Brilho +${(CONFIG.imageEnhancements.brightness - 1) * 100}%`);
    console.log(`   ✓ Saturação +${(CONFIG.imageEnhancements.saturation - 1) * 100}%`);
    console.log(`   ✓ Contraste +${(CONFIG.imageEnhancements.contrast - 1) * 100}%`);
    console.log(`   ✓ Nitidez premium (sigma: ${CONFIG.imageEnhancements.sharpness.sigma})`);
    console.log(`   ✓ Gamma ${CONFIG.imageEnhancements.gamma} (tons de pele)`);
    console.log(`   ✓ DPI: ${CONFIG.density} (web optimized)`);
    console.log(`\n📁 Pasta de saída: ${outputDir}\n`);

    // Gerar HTML de exemplo para uso das imagens
    await generateImageUsageHTML(imageFiles.length, outputDir);

  } catch (error) {
    console.error('\n❌ ERRO AO PROCESSAR IMAGENS:', error);
    process.exit(1);
  }
}

async function generateImageUsageHTML(imageCount, outputDir) {
  const htmlContent = `<!DOCTYPE html>
<html lang="pt-BR">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>Imagens Premium - Full Force Academia</title>
  <style>
    /* ═══════════════════════════════════════════════════════
       HERO SECTION - Proporções otimizadas
       ═══════════════════════════════════════════════════════ */

    .hero-16x9 {
      width: 100%;
      height: 100vh;
      object-fit: cover;
      filter: brightness(0.75); /* Overlay para legibilidade */
    }

    .hero-21x9 {
      width: 100%;
      height: 80vh;
      object-fit: cover;
      filter: brightness(0.75);
    }

    /* ═══════════════════════════════════════════════════════
       GALLERY - Grid responsivo
       ═══════════════════════════════════════════════════════ */

    .gallery {
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(300px, 1fr));
      gap: 1.5rem;
      padding: 2rem;
    }

    .gallery-item {
      overflow: hidden;
      border-radius: 8px;
      box-shadow: 0 4px 6px rgba(0,0,0,0.1);
      transition: transform 0.3s ease, box-shadow 0.3s ease;
    }

    .gallery-item:hover {
      transform: translateY(-5px);
      box-shadow: 0 8px 12px rgba(0,0,0,0.2);
    }

    .gallery-item img {
      width: 100%;
      height: 280px;
      object-fit: cover;
      display: block;
    }

    /* Responsivo */
    @media (max-width: 768px) {
      .gallery {
        grid-template-columns: 1fr;
      }
      .gallery-item img {
        height: 220px;
      }
    }
  </style>
</head>
<body>

<!-- ═══════════════════════════════════════════════════════
     HERO SECTION - Opção 1: 16:9 (Standard Widescreen)
     ═══════════════════════════════════════════════════════ -->
<section class="hero">
  <picture>
    <source srcset="assets/images-premium/fullforce-01-hero-16x9.webp" type="image/webp">
    <img src="assets/images-premium/fullforce-01-hero-16x9.jpg"
         alt="Full Force Academia - Transforme Seu Corpo"
         class="hero-16x9">
  </picture>
</section>

<!-- ═══════════════════════════════════════════════════════
     HERO SECTION - Opção 2: 21:9 (Cinema/Ultrawide)
     ═══════════════════════════════════════════════════════ -->
<section class="hero-ultrawide">
  <picture>
    <source srcset="assets/images-premium/fullforce-01-hero-21x9.webp" type="image/webp">
    <img src="assets/images-premium/fullforce-01-hero-21x9.jpg"
         alt="Full Force Academia - Transforme Seu Corpo"
         class="hero-21x9">
  </picture>
</section>

<!-- ═══════════════════════════════════════════════════════
     SEÇÃO DE MODALIDADES - Imagens responsivas
     ═══════════════════════════════════════════════════════ -->
<section class="modalidades">
${Array.from({ length: Math.min(imageCount, 6) }, (_, i) => {
  const num = (i + 1).toString().padStart(2, '0');
  return `  <!-- Modalidade ${i + 1} -->
  <div class="modalidade-item">
    <picture>
      <source media="(max-width: 640px)"
              srcset="assets/images-premium/fullforce-${num}-mobile.webp"
              type="image/webp">
      <source media="(max-width: 1024px)"
              srcset="assets/images-premium/fullforce-${num}-tablet.webp"
              type="image/webp">
      <source srcset="assets/images-premium/fullforce-${num}-desktop.webp"
              type="image/webp">
      <img src="assets/images-premium/fullforce-${num}-desktop.jpg"
           alt="Full Force - Modalidade ${i + 1}"
           loading="lazy">
    </picture>
  </div>`;
}).join('\n')}
</section>

<!-- ═══════════════════════════════════════════════════════
     GALERIA DE FOTOS - Grid automático
     ═══════════════════════════════════════════════════════ -->
<section class="gallery">
${Array.from({ length: imageCount }, (_, i) => {
  const num = (i + 1).toString().padStart(2, '0');
  return `  <div class="gallery-item">
    <picture>
      <source srcset="assets/images-premium/fullforce-${num}-tablet.webp" type="image/webp">
      <img src="assets/images-premium/fullforce-${num}-tablet.jpg"
           alt="Full Force Academia - Estrutura ${i + 1}"
           loading="lazy">
    </picture>
  </div>`;
}).join('\n')}
</section>

<!-- ═══════════════════════════════════════════════════════
     PERFORMANCE TIPS
     ═══════════════════════════════════════════════════════

     1. PRELOAD de imagens críticas (hero):
     <link rel="preload" as="image" href="assets/images-premium/fullforce-01-hero-16x9.webp" type="image/webp">

     2. LAZY LOADING ativado em todas as imagens abaixo da dobra

     3. WEBP como formato preferencial (fallback para JPG)

     4. Imagens RESPONSIVAS com srcset + media queries

     5. DPI otimizado para web (72 DPI)

     ═══════════════════════════════════════════════════════ -->

</body>
</html>`;

  await fs.writeFile(
    path.join(outputDir, 'image-usage-example.html'),
    htmlContent
  );

  console.log(`📝 Exemplo de uso gerado: image-usage-example.html`);
}

// Executar processamento
processImages();
