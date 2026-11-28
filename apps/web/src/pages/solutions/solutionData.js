// ------------------------------------------------------------
// Content of the three solution pages (importers, exporters, trade teams).
// Section types: cards | flow | side | usecases
// ------------------------------------------------------------

export const IMPORTERS = {
  title: 'For Importers',
  hero: {
    image: '/img/hero-how.jpg',
    ratio: 1882 / 1024,
    artTop: 0.7,
    top: 8.9,
    titleSize: 4.7,
    tagIcon: 'layers',
    tag: 'Import Solutions for Global Buyers',
    title: ['Smarter Importing for', 'Modern Trade Teams'],
    underline: true,
    text: 'Source reliable suppliers, validate trade documents, reduce compliance risk, and keep every import shipment under control with AI-powered workflows.',
    primary: { label: 'Talk to Sales', to: '/contact' },
    secondary: { label: 'See Importer Demo', to: '/solutions/importers#how' },
  },
  sections: [
    {
      type: 'cards',
      id: 'how',
      title: 'How Globiq Helps Importers',
      subtitle:
        'A complete import platform that helps your team source, validate, comply, and manage import operations with speed and confidence.',
      columns: 4,
      items: [
        { icon: 'search', title: 'Find Verified Suppliers', text: 'Discover and vet trusted suppliers before you buy.' },
        { icon: 'document', title: 'Validate Trade Documents', text: 'Review invoices, packing lists, and supporting documents with AI.' },
        { icon: 'shield', title: 'Manage Compliance', text: 'Reduce errors and stay aligned with import requirements.' },
        { icon: 'ship', title: 'Track Import Operations', text: 'Keep visibility across shipments, approvals, and team tasks.' },
      ],
    },
    {
      type: 'usecases',
      id: 'use-cases',
      title: 'Common Importer Use Cases',
      subtitle: 'Practical, high-impact ways import teams use Globiq to get more done.',
      items: [
        { icon: 'award', title: 'Supplier Qualification', text: 'Evaluate and qualify suppliers based on verified information, documents, and compliance status.' },
        { icon: 'document', title: 'Proforma & Invoice Review', text: 'Analyze proforma invoices and commercial invoices, extract key details, and check for consistency and risks.' },
        { icon: 'boxes', title: 'Shipment & Approval Tracking', text: 'Track shipment progress, manage approvals, and keep import operations on schedule.' },
        { icon: 'chartUp', title: 'Market & Quote Comparison', text: 'Compare supplier quotes, evaluate total landed costs, and identify the best sourcing options.' },
      ],
    },
    {
      type: 'side',
      title: 'Why Importers Choose Globiq',
      subtitle: 'The right tools and AI support to make importing simpler, faster, and more reliable.',
      columns: 4,
      items: [
        { icon: 'shield', title: 'Lower Supplier Risk', text: 'Work with verified suppliers and validated information.' },
        { icon: 'lightning', title: 'Faster Decisions', text: 'Get the right insights and answers in minutes, not hours.' },
        { icon: 'eye', title: 'Clearer Visibility', text: 'See the full import picture across suppliers, shipments, and approvals.' },
        { icon: 'users', title: 'Better Team Collaboration', text: 'Keep sourcing, compliance, and operations aligned in one platform.' },
      ],
    },
  ],
  resultsTitle: 'Real Results for Global Import Teams',
  resultsSubtitle: 'Measurable impact for importers of all sizes, across global markets.',
  quote: {
    text: 'Globiq helps our sourcing team move faster and with far more confidence across suppliers and documents.',
    name: 'Maya Hassan',
    role: 'Head of Procurement, Horizon Imports',
  },
  cta: {
    title: 'Ready to Simplify Your Import Operations?',
    text: 'Discover suppliers, review documents, and manage imports with confidence.',
    primary: { label: 'Talk to Sales', to: '/contact' },
    secondary: { label: 'See Importer Demo', to: '/solutions/importers#how' },
  },
}

export const EXPORTERS = {
  title: 'For Exporters',
  hero: {
    image: '/img/hero-solutions.jpg',
    ratio: 2048 / 848,
    artTop: 0.7,
    top: 6.8,
    titleSize: 4.9,
    tagIcon: 'layers',
    tag: 'Export Solutions for Global Sellers',
    title: ['For Exporters'],
    text: 'Helping exporters find qualified buyers, prepare compliant trade documents, manage shipments, and expand into new markets with confidence.',
    primary: { label: 'Start Exporting', to: '/sign-up' },
    secondary: { label: 'See Export Workflows', to: '/solutions/exporters#workflow' },
  },
  sections: [
    {
      type: 'cards',
      title: 'Why Exporters Choose Globiq',
      subtitle:
        'A complete export solution that helps you sell globally with less complexity, lower risk, and greater reach.',
      columns: 4,
      items: [
        { icon: 'search', title: 'Find Qualified Buyers', text: 'Discover and connect with verified, high-intent buyers for your products.' },
        { icon: 'document', title: 'Prepare Export Documents', text: 'Generate accurate, compliant export documents and required trade paperwork.' },
        { icon: 'ship', title: 'Manage Shipments', text: 'Arrange shipments with trusted partners and keep every export in control.' },
        { icon: 'globe', title: 'Expand to New Markets', text: 'Identify market opportunities, understand requirements, and grow your exports globally.' },
      ],
    },
    {
      type: 'flow',
      id: 'workflow',
      title: 'What Exporters Can Do',
      subtitle: 'A simple, end-to-end export workflow from finding buyers to successful delivery.',
      items: [
        { icon: 'search', title: 'Discover Buyers', text: 'Find and evaluate qualified global buyers for your products.' },
        { icon: 'document', title: 'Create Compliant Documents', text: 'Prepare export invoices, packing lists, and other required documents.' },
        { icon: 'ship', title: 'Coordinate Shipment & Compliance', text: 'Book shipments, manage export requirements, and ensure regulatory compliance.' },
        { icon: 'cube', title: 'Track Progress', text: 'Monitor document status, shipment updates, and buyer delivery in real time.' },
      ],
    },
    {
      type: 'side',
      title: 'Built for Export Growth',
      subtitle: 'Powerful capabilities to make exporting easier, faster, and more successful.',
      columns: 4,
      items: [
        { icon: 'rocket', title: 'Better Market Reach', text: 'Access a broader network of global buyers and new market opportunities.' },
        { icon: 'lightning', title: 'Faster Documentation', text: 'Create accurate export documents in minutes with smart, guided workflows.' },
        { icon: 'users', title: 'Smoother Collaboration', text: 'Work seamlessly with buyers, logistics partners, and your team in one platform.' },
        { icon: 'shield', title: 'Compliance Confidence', text: 'Stay aligned with export regulations and destination country requirements.' },
      ],
    },
  ],
  resultsTitle: 'Real Results for Exporters',
  resultsSubtitle: 'Measurable impact for exporters of all sizes, across global markets.',
  quote: {
    text: 'Globiq helped us quickly find reliable buyers, prepare compliant export documents, and manage shipments smoothly. Our exports have grown significantly.',
    name: 'Rahul Mehta',
    role: 'Export Manager, Sunrise Foods Exports',
  },
  cta: {
    title: 'Ready to Grow Your Exports?',
    text: 'Reach more buyers, streamline export operations, and expand into new markets with Globiq.',
    primary: { label: 'Start Exporting', to: '/sign-up' },
    secondary: { label: 'See Export Workflows', to: '/solutions/exporters#workflow' },
  },
}

export const TEAMS = {
  title: 'For Trade Teams',
  hero: {
    image: '/img/hero-about.jpg',
    ratio: 1896 / 820,
    artTop: 0.72,
    top: 8.4,
    titleSize: 4.5,
    tagIcon: 'layers',
    tag: 'Solutions for Collaborative Trade Teams',
    title: ['Built for Modern', 'Trade Teams'],
    text: 'Globiq helps trade teams collaborate across supplier discovery, document review, approvals, task management, and trade workflow visibility in one AI-powered workspace.',
    primary: { label: 'Talk to Sales', to: '/contact' },
    secondary: { label: 'See Team Workflows', to: '/solutions/trade-teams#workflow' },
  },
  sections: [
    {
      type: 'cards',
      title: 'What Trade Teams Can Do',
      columns: 4,
      items: [
        { icon: 'users', title: 'Collaborative Sourcing', text: 'Align buyers, sourcing teams, and operations around the same supplier data.' },
        { icon: 'document', title: 'Document Review Workflows', text: 'Assign, review, validate, and resolve issues in one shared workspace.' },
        { icon: 'clipboardCheck', title: 'Task Management & Approvals', text: 'Track ownership, status, comments, and approvals across trade cases.' },
        { icon: 'eye', title: 'Shared Visibility', text: 'Keep every stakeholder aligned with live updates and audit-ready history.' },
      ],
    },
    {
      type: 'cards',
      title: 'Built for Every Role',
      subtitle: 'Flexible tools for every team involved in global trade.',
      columns: 4,
      items: [
        { icon: 'boxes', title: 'Sourcing Teams', text: 'Find, evaluate, and manage suppliers with shared data and team collaboration.' },
        { icon: 'ship', title: 'Trade Operations', text: 'Run day-to-day trade workflows, coordinate tasks, and keep shipments on track.' },
        { icon: 'shield', title: 'Compliance & Risk', text: 'Validate documents, check compliance, and manage trade risk with full transparency.' },
        { icon: 'fileText', title: 'Document Review Teams', text: 'Analyze, extract, and review key trade documents together to resolve issues faster.' },
      ],
    },
    {
      type: 'flow',
      id: 'workflow',
      title: 'How Teams Work Better with Globiq',
      subtitle: 'A simple, collaborative flow for managing a trade case from start to finish.',
      items: [
        { icon: 'briefcase', title: 'Start a Trade Case', text: 'Create a trade case, add key details, and invite the right team members.' },
        { icon: 'users', title: 'Assign Reviews and Tasks', text: 'Set review owners, assign tasks, and define approvals for a smooth process.' },
        { icon: 'documentCheck', title: 'Validate Documents and Discuss Issues', text: 'Review and validate documents, add comments, and resolve issues together.' },
        { icon: 'checkCircle', title: 'Approve and Move Forward', text: 'Get final approvals, close the review, and move the trade case to the next stage.' },
      ],
    },
  ],
  impact: true,
  resultsTitle: 'Real Team Impact',
  resultsSubtitle: 'See how trade teams stay coordinated, move faster, and manage trade operations with confidence.',
  quote: {
    text: 'Globiq has transformed the way our trade team works together. We collaborate more easily, resolve issues faster, and have complete visibility across every trade case.',
    name: 'Emily Zhang',
    role: 'Trade Team Lead, Global Procurement Co.',
  },
  cta: {
    title: 'Ready to Align Your Trade Team?',
    text: 'Collaborate faster, resolve trade issues together, and manage trade operations with confidence.',
    primary: { label: 'Talk to Sales', to: '/contact' },
    secondary: { label: 'See Team Workflows', to: '/solutions/trade-teams#workflow' },
  },
}

export const SOLUTION_PAGES = {
  importers: IMPORTERS,
  exporters: EXPORTERS,
  'trade-teams': TEAMS,
}
