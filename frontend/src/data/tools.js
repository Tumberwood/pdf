import {
  Combine, Scissors, LayoutGrid, RotateCw, Trash2, Copy, Gauge, Wrench,
  FileText, FileInput, FileSpreadsheet, Presentation, Images, ImageDown, Code2,
  Hash, Droplets, LockKeyhole, KeyRound, PenLine, Crop, SlidersHorizontal,
  ScanText, Type, GitCompare, ScanLine, FileDown, Sparkles,
} from 'lucide-vue-next'

export const categories = [
  {
    id: 'organize',
    name: 'Atur PDF',
    description: 'Susun, pisahkan, dan rapikan dokumen Anda.',
    color: 'from-indigo-500 to-violet-500',
    tools: [
      { slug: 'merge', name: 'Gabungkan PDF', desc: 'Satukan beberapa PDF menjadi satu dokumen.', icon: Combine, keywords: 'gabung merge satukan', enabled: true, multiple: true, minFiles: 2, maxFiles: 20, accept: '.pdf', perFilePages: true, fields: [] },
      { slug: 'split', name: 'Pisahkan PDF', desc: 'Pisahkan per halaman atau rentang tertentu.', icon: Scissors, keywords: 'pisah split halaman', enabled: true, multiple: false, accept: '.pdf', needsPages: false, fields: [
        { key: 'mode', label: 'Metode pemisahan', type: 'select', default: 'all', options: [{ value: 'all', label: 'Satu PDF per halaman' }, { value: 'ranges', label: 'Rentang halaman tertentu' }, { value: 'every', label: 'Tiap N halaman' }] },
        { key: 'ranges', label: 'Rentang halaman', type: 'text', placeholder: '1-3, 4-6, 9', hint: 'Contoh: 1-3, 4-6, 9', showIf: { key: 'mode', value: 'ranges' } },
        { key: 'every', label: 'Halaman per berkas', type: 'number', default: 2, min: 1, max: 500, showIf: { key: 'mode', value: 'every' } },
      ] },
      { slug: 'organize', name: 'Atur Halaman', desc: 'Ubah urutan halaman dengan mudah.', icon: LayoutGrid, keywords: 'urutan susun reorder', enabled: true, multiple: false, accept: '.pdf', fields: [{ key: 'order', label: 'Urutan baru', type: 'text', placeholder: '3,1,2', hint: 'Tulis tiap nomor halaman sekali, dipisah koma. Atau geser halaman di pratinjau.' }] },
      { slug: 'rotate', name: 'Putar PDF', desc: 'Putar seluruh atau sebagian halaman.', icon: RotateCw, keywords: 'rotasi putar', enabled: true, multiple: false, accept: '.pdf', fields: [
        { key: 'angle', label: 'Arah putaran', type: 'select', default: '90', options: [{ value: '90', label: '90 derajat kanan' }, { value: '180', label: '180 derajat' }, { value: '270', label: '90 derajat kiri' }] },
      ] },
      { slug: 'remove', name: 'Hapus Halaman', desc: 'Pilih halaman yang ingin dipertahankan.', icon: Trash2, keywords: 'hapus delete', enabled: true, multiple: false, accept: '.pdf', needsPages: true, fields: [] },
      { slug: 'extract', name: 'Ekstrak Halaman', desc: 'Ambil halaman tertentu ke PDF baru.', icon: Copy, keywords: 'ekstrak ambil copy', enabled: true, multiple: false, accept: '.pdf', needsPages: true, fields: [] },
    ],
  },
  {
    id: 'optimize',
    name: 'Optimasi PDF',
    description: 'Perkecil ukuran dan perbaiki kualitas file.',
    color: 'from-emerald-500 to-teal-500',
    tools: [
      { slug: 'compress', name: 'Kompres PDF', desc: 'Perkecil ukuran file tanpa kehilangan isi.', icon: Gauge, keywords: 'kompres kecil compress', enabled: true, multiple: false, accept: '.pdf', fields: [
        { key: 'level', label: 'Tingkat kompresi', type: 'radio', default: '60', estimate: true, options: [{ value: '40', label: '40%', hint: 'Ukuran terkecil' }, { value: '60', label: '60%', hint: 'Ukuran & kualitas' }, { value: '80', label: '80%', hint: 'Kualitas terbaik' }] },
      ] },
      { slug: 'repair', name: 'Perbaiki PDF', desc: 'Pulihkan PDF yang rusak atau korup.', icon: Wrench, keywords: 'perbaiki repair rusak', enabled: true, multiple: false, accept: '.pdf', fields: [] },
      { slug: 'optimize', name: 'Optimalkan PDF', desc: 'Bersihkan struktur PDF untuk web.', icon: Sparkles, keywords: 'optimasi web linearize', enabled: true, multiple: false, accept: '.pdf', fields: [] },
    ],
  },
  {
    id: 'convert',
    name: 'Konversi',
    description: 'Ubah PDF ke format lain dan sebaliknya.',
    color: 'from-sky-500 to-blue-500',
    tools: [
      { slug: 'pdf-to-word', name: 'PDF ke Word', desc: 'Ubah PDF menjadi dokumen DOCX.', icon: FileText, keywords: 'pdf word docx', enabled: true, multiple: false, accept: '.pdf', fields: [] },
      { slug: 'word-to-pdf', name: 'Word ke PDF', desc: 'Konversi dokumen Word ke PDF.', icon: FileInput, keywords: 'word docx pdf', enabled: true, multiple: true, accept: '.doc,.docx', fields: [] },
      { slug: 'pdf-to-excel', name: 'PDF ke Excel', desc: 'Ekstrak tabel PDF ke XLSX.', icon: FileSpreadsheet, keywords: 'pdf excel xlsx tabel', enabled: true, multiple: false, accept: '.pdf', fields: [] },
      { slug: 'excel-to-pdf', name: 'Excel ke PDF', desc: 'Ubah spreadsheet menjadi PDF.', icon: FileSpreadsheet, keywords: 'excel xlsx pdf', enabled: true, multiple: true, accept: '.xls,.xlsx', fields: [] },
      { slug: 'pdf-to-powerpoint', name: 'PDF ke PowerPoint', desc: 'Jadikan setiap halaman slide PPTX.', icon: Presentation, keywords: 'pdf pptx slide', enabled: true, multiple: false, accept: '.pdf', fields: [] },
      { slug: 'powerpoint-to-pdf', name: 'PowerPoint ke PDF', desc: 'Konversi presentasi ke PDF.', icon: Presentation, keywords: 'pptx pdf slide', enabled: true, multiple: true, accept: '.ppt,.pptx', fields: [] },
      { slug: 'jpg-to-pdf', name: 'JPG ke PDF', desc: 'Gabungkan gambar menjadi satu PDF.', icon: Images, keywords: 'jpg png gambar pdf', enabled: true, multiple: true, accept: '.jpg,.jpeg,.png,.webp,.bmp,.tif,.tiff', fields: [
        { key: 'pageSize', label: 'Ukuran halaman', type: 'select', default: 'a4', options: [{ value: 'a4', label: 'A4' }, { value: 'fit', label: 'Sesuai gambar' }] },
        { key: 'orientation', label: 'Orientasi', type: 'select', default: 'auto', options: [{ value: 'auto', label: 'Otomatis' }, { value: 'portrait', label: 'Potret' }, { value: 'landscape', label: 'Lanskap' }] },
      ] },
      { slug: 'pdf-to-jpg', name: 'PDF ke JPG', desc: 'Simpan halaman PDF sebagai gambar.', icon: ImageDown, keywords: 'pdf jpg gambar image', enabled: true, multiple: false, accept: '.pdf', fields: [
        { key: 'dpi', label: 'Resolusi', type: 'select', default: '150', options: [{ value: '96', label: '96 DPI' }, { value: '150', label: '150 DPI' }, { value: '200', label: '200 DPI' }, { value: '300', label: '300 DPI' }] },
      ] },
      { slug: 'html-to-pdf', name: 'HTML ke PDF', desc: 'Cetak halaman HTML menjadi PDF.', icon: Code2, keywords: 'html pdf web', enabled: true, multiple: false, accept: '.html,.htm,.txt', fields: [] },
    ],
  },
  {
    id: 'edit',
    name: 'Edit PDF',
    description: 'Tambahkan detail dan keamanan dokumen.',
    color: 'from-fuchsia-500 to-pink-500',
    tools: [
      { slug: 'page-numbers', name: 'Nomor Halaman', desc: 'Tambahkan penomoran di posisi pilihan.', icon: Hash, keywords: 'nomor halaman page number romawi', enabled: true, multiple: false, accept: '.pdf', needsPages: true, fields: [
        { key: 'format', label: 'Format nomor', type: 'select', default: 'arabic', options: [{ value: 'arabic', label: 'Angka biasa (1, 2, 3)' }, { value: 'roman_lower', label: 'Romawi kecil (i, ii, iii)' }, { value: 'roman_upper', label: 'Romawi besar (I, II, III)' }] },
        { key: 'position', label: 'Posisi', type: 'select', default: 'bottom-center', options: [{ value: 'bottom-center', label: 'Bawah tengah' }, { value: 'bottom-right', label: 'Bawah kanan' }, { value: 'bottom-left', label: 'Bawah kiri' }, { value: 'top-center', label: 'Atas tengah' }, { value: 'top-right', label: 'Atas kanan' }] },
        { key: 'start', label: 'Nomor awal', type: 'number', default: 1, min: 1, max: 9999 },
        { key: 'prefix', label: 'Awalan teks', type: 'text', placeholder: 'Halaman ' },
        { key: 'fontSize', label: 'Ukuran font', type: 'number', default: 11, min: 6, max: 72 },
      ] },
      { slug: 'watermark', name: 'Watermark', desc: 'Tambahkan watermark teks atau gambar ke PDF.', icon: Droplets, keywords: 'watermark tanda air logo', enabled: true, multiple: false, accept: '.pdf', needsPages: true, fields: [
        { key: 'mode', label: 'Jenis watermark', type: 'select', default: 'text', options: [{ value: 'text', label: 'Teks' }, { value: 'image', label: 'Gambar' }] },
        { key: 'text', label: 'Teks watermark', type: 'text', placeholder: 'KONFIDENSIAL', showIf: { key: 'mode', value: 'text' } },
        { key: 'imageData', label: 'Gambar watermark (PNG/JPG)', type: 'file', accept: '.png,.jpg,.jpeg', showIf: { key: 'mode', value: 'image' } },
        { key: 'fontSize', label: 'Ukuran teks', type: 'number', default: 48, min: 8, max: 200, showIf: { key: 'mode', value: 'text' } },
        { key: 'color', label: 'Warna teks', type: 'text', placeholder: '#7A7F99', showIf: { key: 'mode', value: 'text' } },
        { key: 'imageScale', label: 'Ukuran gambar (%)', type: 'number', default: 35, min: 5, max: 100, showIf: { key: 'mode', value: 'image' } },
        { key: 'opacity', label: 'Opasitas (0,02 - 1)', type: 'number', default: 0.2, min: 0.02, max: 1 },
        { key: 'angle', label: 'Rotasi', type: 'select', default: '45', options: [{ value: '0', label: '0 derajat' }, { value: '45', label: '45 derajat' }, { value: '90', label: '90 derajat' }, { value: '135', label: '135 derajat' }] },
        { key: 'position', label: 'Posisi', type: 'select', default: 'center', options: [{ value: 'center', label: 'Tengah' }, { value: 'top-left', label: 'Atas kiri' }, { value: 'top-right', label: 'Atas kanan' }, { value: 'bottom-left', label: 'Bawah kiri' }, { value: 'bottom-right', label: 'Bawah kanan' }] },
      ] },
      { slug: 'protect', name: 'Lindungi PDF', desc: 'Enkripsi PDF dengan password.', icon: LockKeyhole, keywords: 'password lindungi enkripsi', enabled: true, multiple: false, accept: '.pdf', fields: [
        { key: 'password', label: 'Password', type: 'password', placeholder: 'Minimal 4 karakter' },
        { key: 'ownerPassword', label: 'Password pemilik (opsional)', type: 'password', placeholder: 'Untuk akses penuh' },
      ] },
      { slug: 'unlock', name: 'Buka Kunci PDF', desc: 'Hapus proteksi PDF. Password hanya diperlukan jika file memang terenkripsi.', icon: KeyRound, keywords: 'unlock buka kunci password', enabled: true, multiple: false, accept: '.pdf', fields: [{ key: 'password', label: 'Password PDF (jika diminta)', type: 'password', placeholder: 'Kosongkan jika PDF tidak pakai password buka' }] },
      { slug: 'sign', name: 'Tanda Tangan', desc: 'Tempatkan tanda tangan visual di PDF.', icon: PenLine, keywords: 'tanda tangan sign', enabled: true, multiple: false, accept: '.pdf', fields: [
        { key: 'text', label: 'Nama penandatangan', type: 'text', placeholder: 'Nama Anda' },
        { key: 'imageData', label: 'Gambar tanda tangan (opsional)', type: 'file', accept: '.png,.jpg,.jpeg' },
        { key: 'position', label: 'Posisi', type: 'select', default: 'bottom-right', options: [{ value: 'bottom-right', label: 'Bawah kanan' }, { value: 'bottom-left', label: 'Bawah kiri' }, { value: 'top-right', label: 'Atas kanan' }, { value: 'top-left', label: 'Atas kiri' }] },
        { key: 'fontSize', label: 'Ukuran', type: 'number', default: 20, min: 8, max: 72 },
      ] },
      { slug: 'crop', name: 'Potong PDF', desc: 'Sesuaikan batas halaman dokumen.', icon: Crop, keywords: 'crop potong margin', enabled: true, multiple: false, accept: '.pdf', fields: [
        { key: 'top', label: 'Margin atas (poin)', type: 'number', default: 0, min: 0, max: 500 },
        { key: 'bottom', label: 'Margin bawah (poin)', type: 'number', default: 0, min: 0, max: 500 },
        { key: 'left', label: 'Margin kiri (poin)', type: 'number', default: 0, min: 0, max: 500 },
        { key: 'right', label: 'Margin kanan (poin)', type: 'number', default: 0, min: 0, max: 500 },
      ] },
      { slug: 'metadata', name: 'Edit Metadata', desc: 'Ubah judul, penulis, dan info PDF.', icon: SlidersHorizontal, keywords: 'metadata judul penulis', enabled: true, multiple: false, accept: '.pdf', fields: [
        { key: 'title', label: 'Judul', type: 'text', placeholder: 'Judul dokumen' },
        { key: 'author', label: 'Penulis', type: 'text', placeholder: 'Nama penulis' },
        { key: 'subject', label: 'Subjek', type: 'text', placeholder: 'Subjek dokumen' },
        { key: 'keywords', label: 'Kata kunci', type: 'text', placeholder: 'pisah dengan koma' },
        { key: 'creator', label: 'Pembuat', type: 'text', placeholder: 'Nama aplikasi' },
      ] },
    ],
  },
  {
    id: 'advanced',
    name: 'Lanjutan',
    description: 'OCR, teks, perbandingan, dan pemindaian.',
    color: 'from-amber-500 to-orange-500',
    tools: [
      { slug: 'ocr', name: 'OCR PDF', desc: 'Buat teks bisa dicari dari hasil pindai.', icon: ScanText, keywords: 'ocr teks scan', enabled: true, multiple: false, accept: '.pdf', fields: [{ key: 'language', label: 'Bahasa dokumen', type: 'select', default: 'eng', options: [{ value: 'eng', label: 'Inggris' }, { value: 'ind', label: 'Indonesia' }, { value: 'eng+ind', label: 'Inggris + Indonesia' }] }] },
      { slug: 'extract-text', name: 'Ekstrak Teks', desc: 'Ambil seluruh teks dari PDF.', icon: Type, keywords: 'ekstrak teks text', enabled: true, multiple: false, accept: '.pdf', fields: [{ key: 'header', label: 'Pemisah halaman', type: 'select', default: 'true', options: [{ value: 'true', label: 'Tampilkan nomor halaman' }, { value: 'false', label: 'Teks saja' }] }] },
      { slug: 'compare', name: 'Bandingkan PDF', desc: 'Lihat perbedaan dua dokumen.', icon: GitCompare, keywords: 'bandingkan compare diff', enabled: true, multiple: true, minFiles: 2, maxFiles: 2, accept: '.pdf', fields: [] },
      { slug: 'scan-to-pdf', name: 'Scan ke PDF', desc: 'Ubah hasil pindai gambar ke PDF.', icon: ScanLine, keywords: 'scan gambar pdf', enabled: true, multiple: true, accept: '.jpg,.jpeg,.png,.webp,.bmp,.tif,.tiff', fields: [
        { key: 'mode', label: 'Mode warna', type: 'select', default: 'grayscale', options: [{ value: 'color', label: 'Warna' }, { value: 'grayscale', label: 'Abu-abu' }, { value: 'blackwhite', label: 'Hitam putih' }] },
        { key: 'contrast', label: 'Kontras (0,5 - 3)', type: 'number', default: 1.3, min: 0.5, max: 3 },
      ] },
    ],
  },
]

export const allTools = categories.flatMap((category) =>
  category.tools.map((tool) => ({ ...tool, category: category.id, categoryName: category.name, color: category.color })),
)

export const enabledTools = allTools.filter((tool) => tool.enabled)

export function findTool(slug) {
  return allTools.find((tool) => tool.slug === slug)
}
