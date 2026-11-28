// ------------------------------------------------------------
// Placeholder data for the Explore Trade pages.
//
// These suppliers are SYNTHETIC. Replace with data from the
// Backend API when it exists.
// ------------------------------------------------------------

export const EXPLORE_TABS = [
  { id: 'suppliers', label: 'Suppliers', icon: 'building' },
  { id: 'buyers', label: 'Buyers', icon: 'users' },
  { id: 'products', label: 'Products', icon: 'cube' },
  { id: 'markets', label: 'Markets', icon: 'globe' },
]

export const COUNTRY_OPTIONS = [
  { id: 'Egypt', count: 42 },
  { id: 'Turkey', count: 18 },
  { id: 'Spain', count: 12 },
  { id: 'Morocco', count: 9 },
]

export const SORT_OPTIONS = [
  { id: 'relevance', label: 'Relevance' },
  { id: 'name', label: 'Name (A-Z)' },
]

// Picture used for each product name.
export const PRODUCT_PHOTOS = {
  Oranges: '/img/prod-oranges.jpg',
  Grapes: '/img/prod-grapes.jpg',
  Mangoes: '/img/prod-mangoes.jpg',
  Pomegranates: '/img/prod-pomegranates.jpg',
  Apples: '/img/fruit-apples.jpg',
}

export const SUPPLIERS = [
  {
    slug: 'nile-fresh-fruits',
    name: 'Nile Fresh Fruits Co.',
    city: 'Cairo',
    country: 'Egypt',
    role: 'Supplier & Exporter',
    mainProducts: 'Oranges, Mandarins, Grapefruits',
    tags: ['Oranges', 'Citrus', 'Grapefruits'],
    markets: [
      { flag: 'EU', label: 'EU' },
      { flag: 'UAE', label: 'GCC' },
      { flag: 'CN', label: 'Asia' },
    ],
    certifications: ['GlobalG.A.P.', 'HACCP'],
    photo: '/img/fruit-oranges.jpg',
    profile: {
      type: 'Supplier & Exporter',
      established: '2010',
      size: '51 - 200 employees',
      website: 'www.nilefreshfruits.com',
      summary:
        'Leading exporter of premium fresh fruits, specializing in citrus, grapes, mangoes, and pomegranates, with a strong global export experience.',
      about:
        'Nile Fresh Fruits Co. is an Egyptian leading exporter of high-quality fresh fruits, with a strong track record in international markets. The company focuses on quality, food safety, and reliable supply throughout the year.',
      tags: ['Oranges', 'Grapes', 'Mangoes', 'Pomegranates'],
      products: ['Oranges', 'Grapes', 'Mangoes', 'Pomegranates'],
      markets: [
        { flag: 'EU', label: 'EU' },
        { flag: 'UAE', label: 'UAE' },
        { flag: 'KSA', label: 'KSA' },
        { flag: 'UK', label: 'UK' },
        { flag: 'CN', label: 'China' },
      ],
      moreMarkets: 10,
      verification: [
        'Business Registration',
        'Export License',
        'Food Safety Certificate (GlobalG.A.P. / HACCP)',
        'Company Profile',
      ],
      highlights: [
        { icon: 'ship', value: '10+', label: 'Years of Export Experience' },
        { icon: 'cube', value: '15+', label: 'Export Markets' },
        { icon: 'users', value: '50+', label: 'Product Varieties' },
      ],
    },
  },
  {
    slug: 'delta-agro-export',
    name: 'Delta Agro Export',
    city: 'Alexandria',
    country: 'Egypt',
    role: 'Exporter',
    mainProducts: 'Apples, Pears, Pomegranates',
    tags: ['Apples', 'Pears', 'Pomegranates'],
    markets: [
      { flag: 'UK', label: 'UK' },
      { flag: 'KSA', label: 'KSA' },
      { flag: 'EU', label: 'EU' },
    ],
    certifications: ['GlobalG.A.P.', 'ISO 22000'],
    photo: '/img/fruit-apples.jpg',
    profile: {
      type: 'Exporter',
      established: '2014',
      size: '11 - 50 employees',
      website: 'www.deltaagroexport.com',
      summary:
        'Exporter of apples, pears, and pomegranates packed for retail and wholesale buyers.',
      about:
        'Delta Agro Export sources fruit from partner farms and packs it for export. The company focuses on consistent quality and on-time shipments.',
      tags: ['Apples', 'Pears', 'Pomegranates'],
      products: ['Apples', 'Pomegranates'],
      markets: [
        { flag: 'UK', label: 'UK' },
        { flag: 'KSA', label: 'KSA' },
        { flag: 'EU', label: 'EU' },
      ],
      moreMarkets: 4,
      verification: ['Business Registration', 'Export License', 'Company Profile'],
      highlights: [
        { icon: 'ship', value: '8+', label: 'Years of Export Experience' },
        { icon: 'cube', value: '7+', label: 'Export Markets' },
        { icon: 'users', value: '20+', label: 'Product Varieties' },
      ],
    },
  },
  {
    slug: 'mediterranean-fruits',
    name: 'Mediterranean Fruits',
    city: 'Giza',
    country: 'Egypt',
    role: 'Producer & Exporter',
    mainProducts: 'Grapes, Mangoes, Citrus',
    tags: ['Grapes', 'Mangoes', 'Citrus'],
    markets: [
      { flag: 'UAE', label: 'UAE' },
      { flag: 'CN', label: 'Asia' },
    ],
    certifications: ['BRC', 'ISO 22000'],
    photo: '/img/fruit-grapes.jpg',
    profile: {
      type: 'Producer & Exporter',
      established: '2012',
      size: '51 - 200 employees',
      website: 'www.mediterraneanfruits.com',
      summary:
        'Producer and exporter of table grapes, mangoes, and citrus for Gulf and Asian markets.',
      about:
        'Mediterranean Fruits grows and packs fruit on its own farms. The company supplies retail chains and wholesalers with a focus on freshness.',
      tags: ['Grapes', 'Mangoes', 'Citrus'],
      products: ['Grapes', 'Mangoes'],
      markets: [
        { flag: 'UAE', label: 'UAE' },
        { flag: 'CN', label: 'China' },
      ],
      moreMarkets: 6,
      verification: ['Business Registration', 'Export License', 'Company Profile'],
      highlights: [
        { icon: 'ship', value: '9+', label: 'Years of Export Experience' },
        { icon: 'cube', value: '9+', label: 'Export Markets' },
        { icon: 'users', value: '30+', label: 'Product Varieties' },
      ],
    },
  },
]

export function findSupplier(slug) {
  return SUPPLIERS.find((supplier) => supplier.slug === slug)
}
