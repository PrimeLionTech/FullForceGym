const sharp = require('sharp');
const fs = require('fs').promises;
const path = require('path');

// Configurações de otimização para landing page de academia
const CONFIG = {
  // Paleta de cores da marca (Full Force - laranja vibrante)
  brandColor: { r: 255, g: 107, b: 0 }, // #ff6b00

  // Tamanhos responsivos
  sizes: {
    desktop: 1920,
    tablet: 1024,
    mobile: 640
  },

  // Ajustes de imagem para transmitir energia e profissionalismo
  imageEnhancements: {
    brightness: 1.05,      // +5% de brilho
    saturation: 1.2,       // +20% de saturação (cores mais vibrantes)
    contrast: 1.15,        // +15% de contraste
    sharpness: 2.0         // Nitidez moderada
  },

  // Qualidade de saída
  quality: {
    jpeg: 90,
    webp: 85
  }
};

async function processImages() {
  const inputDir = path.join(__dirname, 'assets', 'temp-images');
  const outputDir = path.join(__dirname, 'assets', 'images');

  try {
    // Criar diretório de saída se não existir
    await fs.mkdir(outputDir, { recursive: true });

    // Ler todas as imagens do diretório
    const files = await fs.readdir(inputDir);
    const imageFiles = files.filter(f => f.toLowerCase().endsWith('.jpeg') || f.toLowerCase().endsWith('.jpg'));

    console.log(`🎨 Processando ${imageFiles.length} imagens...\n`);

    for (let i = 0; i < imageFiles.length; i++) {
      const file = imageFiles[i];
      const inputPath = path.join(inputDir, file);

      // Gerar nome limpo para arquivo de saída
      const cleanName = `fullforce-${(i + 1).toString().padStart(2, '0')}`;

      console.log(`📸 Processando: ${file} → ${cleanName}`);

      // Ler imagem original
      const image = sharp(inputPath);
      const metadata = await image.metadata();

      // Determinar tipo de imagem baseado em dimensões
      const isLandscape = metadata.width > metadata.height;
      const aspectRatio = metadata.width / metadata.height;

      // Aplicar melhorias de qualidade
      const enhancedImage = image
        .modulate({
          brightness: CONFIG.imageEnhancements.brightness,
          saturation: CONFIG.imageEnhancements.saturation
        })
        .linear(CONFIG.imageEnhancements.contrast, -(128 * (CONFIG.imageEnhancements.contrast - 1)))
        .sharpen({ sigma: CONFIG.imageEnhancements.sharpness });

      // Processar em múltiplos tamanhos
      for (const [sizeName, width] of Object.entries(CONFIG.sizes)) {
        // JPEG otimizado
        await enhancedImage
          .clone()
          .resize(width, null, {
            fit: 'inside',
            withoutEnlargement: true
          })
          .jpeg({
            quality: CONFIG.quality.jpeg,
            progressive: true,
            optimizeScans: true
          })
          .toFile(path.join(outputDir, `${cleanName}-${sizeName}.jpg`));

        // WebP otimizado (melhor compressão)
        await enhancedImage
          .clone()
          .resize(width, null, {
            fit: 'inside',
            withoutEnlargement: true
          })
          .webp({
            quality: CONFIG.quality.webp,
            effort: 6
          })
          .toFile(path.join(outputDir, `${cleanName}-${sizeName}.webp`));
      }

      // Criar versão hero (proporção 16:9 para seção principal)
      if (isLandscape) {
        const heroHeight = Math.round(1920 / 16 * 9);

        await enhancedImage
          .clone()
          .resize(1920, heroHeight, {
            fit: 'cover',
            position: 'center'
          })
          .jpeg({
            quality: CONFIG.quality.jpeg,
            progressive: true
          })
          .toFile(path.join(outputDir, `${cleanName}-hero.jpg`));

        await enhancedImage
          .clone()
          .resize(1920, heroHeight, {
            fit: 'cover',
            position: 'center'
          })
          .webp({
            quality: CONFIG.quality.webp,
            effort: 6
          })
          .toFile(path.join(outputDir, `${cleanName}-hero.webp`));
      }

      console.log(`  ✅ ${cleanName} processado com sucesso`);
    }

    console.log(`\n🎉 Processamento concluído!`);
    console.log(`📁 Imagens salvas em: ${outputDir}`);
    console.log(`\n📊 Estatísticas:`);
    console.log(`  • ${imageFiles.length} imagens originais processadas`);
    console.log(`  • ${imageFiles.length * 6} arquivos otimizados gerados`);
    console.log(`  • Tamanhos: Desktop (1920px), Tablet (1024px), Mobile (640px)`);
    console.log(`  • Formatos: JPG (compatibilidade) + WebP (performance)`);

    // Gerar HTML de exemplo para uso das imagens
    await generateImageUsageHTML(imageFiles.length, outputDir);

  } catch (error) {
    console.error('❌ Erro ao processar imagens:', error);
    process.exit(1);
  }
}

async function generateImageUsageHTML(imageCount, outputDir) {
  const htmlContent = `<!-- Imagens Otimizadas - Full Force Academia -->

<!-- Hero Section (use imagens landscape com -hero) -->
<picture>
  <source srcset="assets/images/fullforce-01-hero.webp" type="image/webp">
  <img src="assets/images/fullforce-01-hero.jpg" alt="Full Force Academia - Área de Musculação" class="hero-image">
</picture>

<!-- Seção de Modalidades (use imagens específicas de cada área) -->
${Array.from({ length: Math.min(imageCount, 6) }, (_, i) => {
  const num = (i + 1).toString().padStart(2, '0');
  return `<!-- Modalidade ${i + 1} -->
<picture>
  <source media="(max-width: 640px)" srcset="assets/images/fullforce-${num}-mobile.webp" type="image/webp">
  <source media="(max-width: 1024px)" srcset="assets/images/fullforce-${num}-tablet.webp" type="image/webp">
  <source srcset="assets/images/fullforce-${num}-desktop.webp" type="image/webp">
  <img src="assets/images/fullforce-${num}-desktop.jpg"
       alt="Full Force - Modalidade ${i + 1}"
       loading="lazy">
</picture>`;
}).join('\n\n')}

<!-- Galeria de Fotos -->
<div class="gallery">
${Array.from({ length: imageCount }, (_, i) => {
  const num = (i + 1).toString().padStart(2, '0');
  return `  <div class="gallery-item">
    <picture>
      <source srcset="assets/images/fullforce-${num}-tablet.webp" type="image/webp">
      <img src="assets/images/fullforce-${num}-tablet.jpg"
           alt="Full Force Academia - Foto ${i + 1}"
           loading="lazy">
    </picture>
  </div>`;
}).join('\n')}
</div>

<!-- CSS Recomendado -->
<style>
/* Hero Image com overlay para texto */
.hero-image {
  width: 100%;
  height: 100vh;
  object-fit: cover;
  filter: brightness(0.7); /* Escurece para texto branco */
}

/* Gallery Grid */
.gallery {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(300px, 1fr));
  gap: 1rem;
  padding: 2rem;
}

.gallery-item img {
  width: 100%;
  height: 250px;
  object-fit: cover;
  border-radius: 8px;
  transition: transform 0.3s ease;
}

.gallery-item img:hover {
  transform: scale(1.05);
}
</style>`;

  await fs.writeFile(
    path.join(outputDir, 'image-usage-example.html'),
    htmlContent
  );

  console.log(`\n📝 Exemplo de uso gerado: ${path.join(outputDir, 'image-usage-example.html')}`);
}

// Executar processamento
processImages();
