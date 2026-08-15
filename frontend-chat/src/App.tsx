import React, { useState, useEffect } from 'react';
import {
  ShoppingCart,
  Search,
  ShieldCheck,
  Truck,
  Clock,
  RefreshCw,
  Sparkles,
  ArrowRight,
  Package,
  CheckCircle2,
  FileText,
  HelpCircle,
  X,
  CreditCard,
  Lock,
  Wrench,
  AlertCircle,
  User,
  LogIn,
  LogOut
} from 'lucide-react';
import { ChatWidget } from './components/ChatWidget';
import { AuthModal } from './components/AuthModal';

interface Product {
  id: string;
  name: string;
  category: string;
  price: number;
  rating: number;
  warranty: string;
  returnEligible: boolean;
  image: string;
}

const FEATURED_PRODUCTS: Product[] = [
  {
    id: 'prod-01',
    name: 'NovaSound Pro Wireless ANC Headphones',
    category: 'Electronics',
    price: 149.99,
    rating: 4.8,
    warranty: '1-Year Limited Manufacturer Warranty',
    returnEligible: true,
    image: '🎧'
  },
  {
    id: 'prod-02',
    name: 'NovaFit Chronos GPS Smartwatch',
    category: 'Electronics',
    price: 199.50,
    rating: 4.9,
    warranty: '1-Year Limited Manufacturer Warranty',
    returnEligible: true,
    image: '⌚'
  },
  {
    id: 'prod-03',
    name: 'UltraGlide Mechanical Gaming Keyboard',
    category: 'Electronics',
    price: 89.00,
    rating: 4.7,
    warranty: '1-Year Limited Manufacturer Warranty',
    returnEligible: true,
    image: '⌨️'
  },
  {
    id: 'prod-04',
    name: 'AeroView 4K Ultra-Wide Curved Monitor',
    category: 'Electronics',
    price: 449.00,
    rating: 4.9,
    warranty: '1-Year Limited Manufacturer Warranty',
    returnEligible: true,
    image: '🖥️'
  },
  {
    id: 'prod-05',
    name: 'SwiftPower 65W GaN Fast Charger',
    category: 'Electronics',
    price: 34.99,
    rating: 4.6,
    warranty: '1-Year Limited Manufacturer Warranty',
    returnEligible: true,
    image: '🔌'
  },
  {
    id: 'prod-06',
    name: 'ErgoPulse Wireless Ergonomic Mouse',
    category: 'Electronics',
    price: 49.99,
    rating: 4.7,
    warranty: '1-Year Limited Manufacturer Warranty',
    returnEligible: true,
    image: '🖱️'
  }
];

export function App() {
  const [activeModal, setActiveModal] = useState<'policies' | 'tracker' | 'cart' | null>(null);
  const [isAuthModalOpen, setIsAuthModalOpen] = useState(false);
  const [currentUser, setCurrentUser] = useState<{ email: string; name: string; token: string } | null>(() => {
    const saved = localStorage.getItem('novacart_customer_session');
    if (saved) {
      try {
        return JSON.parse(saved);
      } catch (e) {
        return null;
      }
    }
    return null;
  });
  const [searchQuery, setSearchQuery] = useState('');
  const [cartItems, setCartItems] = useState<{ product: Product; quantity: number }[]>([
    { product: FEATURED_PRODUCTS[0], quantity: 1 }
  ]);
  const [orderIdInput, setOrderIdInput] = useState('NC-98214');
  const [searchedOrder, setSearchedOrder] = useState<any>({
    id: 'NC-98214',
    item: 'NovaSound Pro Wireless ANC Headphones',
    status: 'In Transit',
    tier: 'Express Shipping (1-2 Days)',
    estimatedDelivery: 'Tomorrow by 4:00 PM',
    address: '452 Innovation Blvd, Suite 300'
  });
  const [chatTriggerQuery, setChatTriggerQuery] = useState<string | null>(null);
  const [isChatOpen, setIsChatOpen] = useState(false);

  // Close modals on Escape key press
  useEffect(() => {
    const handleKeyDown = (e: KeyboardEvent) => {
      if (e.key === 'Escape') {
        setActiveModal(null);
      }
    };
    window.addEventListener('keydown', handleKeyDown);
    return () => window.removeEventListener('keydown', handleKeyDown);
  }, []);

  const openChatWith = (query: string) => {
    setChatTriggerQuery(query);
    setIsChatOpen(true);
    // Dispatch global event for instant open
    window.dispatchEvent(new CustomEvent('novacart-open-chat', { detail: { query } }));
  };

  const addToCart = (product: Product) => {
    setCartItems((prev) => {
      const existing = prev.find((item) => item.product.id === product.id);
      if (existing) {
        return prev.map((item) =>
          item.product.id === product.id ? { ...item, quantity: item.quantity + 1 } : item
        );
      }
      return [...prev, { product, quantity: 1 }];
    });
    setActiveModal('cart');
  };

  const filteredProducts = FEATURED_PRODUCTS.filter(
    (p) =>
      p.name.toLowerCase().includes(searchQuery.toLowerCase()) ||
      p.category.toLowerCase().includes(searchQuery.toLowerCase())
  );

  const cartTotal = cartItems.reduce((acc, item) => acc + item.product.price * item.quantity, 0);

  return (
    <div style={{ minHeight: '100vh', display: 'flex', flexDirection: 'column', background: '#f8fafc', color: '#0f172a' }}>
      {/* Top Banner (Interactive) */}
      <div
        onClick={() => openChatWith('Hello! What can you help me with?')}
        style={{
          background: 'linear-gradient(90deg, #2563eb 0%, #3b82f6 50%, #1d4ed8 100%)',
          color: '#ffffff',
          padding: '8px 24px',
          fontSize: '13px',
          fontWeight: 600,
          display: 'flex',
          alignItems: 'center',
          justifyContent: 'center',
          gap: '8px',
          cursor: 'pointer',
          transition: 'opacity 0.2s'
        }}
        onMouseEnter={(e) => (e.currentTarget.style.opacity = '0.95')}
        onMouseLeave={(e) => (e.currentTarget.style.opacity = '1')}
      >
        <Sparkles size={16} />
        <span>Try our new 24/7 AI Resolution Assistant in the bottom-right corner! (Click to launch)</span>
      </div>

      {/* Navigation */}
      <nav style={{
        display: 'flex',
        alignItems: 'center',
        justifyContent: 'space-between',
        padding: '16px 40px',
        borderBottom: '1px solid #e2e8f0',
        background: 'rgba(255, 255, 255, 0.95)',
        backdropFilter: 'blur(12px)',
        position: 'sticky',
        top: 0,
        zIndex: 100
      }}>
        {/* Brand */}
        <div
          onClick={() => {
            setSearchQuery('');
            setActiveModal(null);
          }}
          style={{ display: 'flex', alignItems: 'center', gap: '10px', cursor: 'pointer' }}
        >
          <div style={{
            width: '38px',
            height: '38px',
            borderRadius: '10px',
            background: 'linear-gradient(135deg, #2563eb 0%, #3b82f6 100%)',
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'center',
            color: '#fff',
            fontWeight: 800,
            fontSize: '18px',
            boxShadow: '0 4px 12px rgba(37, 99, 235, 0.3)'
          }}>
            I
          </div>
          <div>
            <span style={{ fontSize: '20px', fontWeight: 800, color: '#0f172a', letterSpacing: '-0.02em' }}>Instant AI</span>
            <span style={{ fontSize: '11px', color: '#2563eb', marginLeft: '6px', fontWeight: 600, textTransform: 'uppercase' }}>Support</span>
          </div>
        </div>

        {/* Navigation Links */}
        <div style={{ display: 'flex', alignItems: 'center', gap: '28px', color: '#475569', fontSize: '14px', fontWeight: 500 }}>
          <button
            onClick={() => {
              setSearchQuery('');
              const prodElem = document.getElementById('products-section');
              prodElem?.scrollIntoView({ behavior: 'smooth' });
            }}
            style={{ background: 'none', border: 'none', color: '#0f172a', fontWeight: 700, cursor: 'pointer', fontSize: '14px' }}
          >
            Products
          </button>

          <button
            onClick={() => {
              setSearchQuery('Electronics');
              const prodElem = document.getElementById('products-section');
              prodElem?.scrollIntoView({ behavior: 'smooth' });
            }}
            style={{ background: 'none', border: 'none', color: '#475569', cursor: 'pointer', fontSize: '14px' }}
          >
            Electronics
          </button>

          <button
            id="btn-support-policies"
            onClick={() => setActiveModal('policies')}
            style={{
              background: '#eff6ff',
              border: '1px solid #bfdbfe',
              borderRadius: '8px',
              padding: '6px 12px',
              color: '#1d4ed8',
              cursor: 'pointer',
              fontSize: '13px',
              fontWeight: 600,
              display: 'flex',
              alignItems: 'center',
              gap: '6px'
            }}
          >
            <FileText size={14} />
            <span>Support Policies (POL-2026-V1)</span>
          </button>

          <button
            id="btn-track-order"
            onClick={() => setActiveModal('tracker')}
            style={{
              background: '#ecfdf5',
              border: '1px solid #a7f3d0',
              borderRadius: '8px',
              padding: '6px 12px',
              color: '#047857',
              cursor: 'pointer',
              fontSize: '13px',
              fontWeight: 600,
              display: 'flex',
              alignItems: 'center',
              gap: '6px'
            }}
          >
            <Truck size={14} />
            <span>Track Order</span>
          </button>
        </div>

        {/* Right Search & Cart */}
        <div style={{ display: 'flex', alignItems: 'center', gap: '16px' }}>
          <div style={{
            display: 'flex',
            alignItems: 'center',
            gap: '8px',
            background: '#f8fafc',
            border: '1px solid #cbd5e1',
            borderRadius: '20px',
            padding: '6px 14px',
            color: '#0f172a',
            fontSize: '13px'
          }}>
            <Search size={14} color="#64748b" />
            <input
              type="text"
              placeholder="Search products or policy..."
              value={searchQuery}
              onChange={(e) => setSearchQuery(e.target.value)}
              onKeyDown={(e) => {
                if (e.key === 'Enter' && searchQuery.trim()) {
                  const prodElem = document.getElementById('products-section');
                  prodElem?.scrollIntoView({ behavior: 'smooth' });
                }
              }}
              style={{
                background: 'transparent',
                border: 'none',
                outline: 'none',
                color: '#0f172a',
                fontSize: '13px',
                width: '160px'
              }}
            />
          </div>

          {/* User Sign In / Account Badge */}
          {currentUser ? (
            <div style={{ display: 'flex', alignItems: 'center', gap: '10px', background: '#eff6ff', border: '1px solid #bfdbfe', borderRadius: '20px', padding: '4px 12px' }}>
              <div style={{ width: '26px', height: '26px', borderRadius: '50%', background: '#2563eb', color: '#fff', fontSize: '12px', fontWeight: 700, display: 'flex', alignItems: 'center', justifyContent: 'center' }}>
                {currentUser.name.charAt(0).toUpperCase()}
              </div>
              <span style={{ fontSize: '12px', color: '#1e40af', fontWeight: 600 }}>{currentUser.name}</span>
              <button
                onClick={() => {
                  setCurrentUser(null);
                  localStorage.removeItem('novacart_customer_session');
                }}
                title="Sign Out"
                style={{ background: 'none', border: 'none', color: '#ef4444', cursor: 'pointer', padding: '2px' }}
              >
                <LogOut size={14} />
              </button>
            </div>
          ) : (
            <button
              onClick={() => setIsAuthModalOpen(true)}
              style={{
                background: 'linear-gradient(135deg, #2563eb 0%, #3b82f6 100%)',
                border: 'none',
                borderRadius: '20px',
                padding: '6px 14px',
                color: '#ffffff',
                fontSize: '12px',
                fontWeight: 700,
                cursor: 'pointer',
                display: 'flex',
                alignItems: 'center',
                gap: '6px',
                boxShadow: '0 4px 10px rgba(37, 99, 235, 0.25)'
              }}
            >
              <LogIn size={14} />
              <span>Sign In with Gmail</span>
            </button>
          )}

          <button
            id="btn-cart"
            onClick={() => setActiveModal('cart')}
            style={{
              background: '#f1f5f9',
              border: '1px solid #cbd5e1',
              borderRadius: '20px',
              padding: '8px 16px',
              color: '#0f172a',
              display: 'flex',
              alignItems: 'center',
              gap: '8px',
              cursor: 'pointer',
              position: 'relative'
            }}
          >
            <ShoppingCart size={18} />
            <span style={{ fontSize: '13px', fontWeight: 600 }}>Cart</span>
            {cartItems.length > 0 && (
              <span style={{
                background: '#2563eb',
                color: '#fff',
                fontSize: '11px',
                fontWeight: 700,
                borderRadius: '10px',
                padding: '1px 6px'
              }}>
                {cartItems.reduce((acc, i) => acc + i.quantity, 0)}
              </span>
            )}
          </button>
        </div>
      </nav>

      {/* Hero Section */}
      <main style={{ flex: 1, maxWidth: '1200px', margin: '0 auto', padding: '50px 24px', width: '100%' }}>
        <div style={{ textAlign: 'center', marginBottom: '50px' }}>
          <div style={{
            display: 'inline-flex',
            alignItems: 'center',
            gap: '8px',
            background: '#eff6ff',
            border: '1px solid #bfdbfe',
            borderRadius: '20px',
            padding: '6px 16px',
            color: '#1d4ed8',
            fontSize: '13px',
            fontWeight: 600,
            marginBottom: '20px'
          }}>
            <ShieldCheck size={16} />
            <span>Instant AI Support Operations 2026</span>
          </div>

          <h1 style={{ fontSize: '46px', fontWeight: 800, color: '#0f172a', letterSpacing: '-0.03em', lineHeight: '1.2', marginBottom: '16px' }}>
            Instant, Grounded AI Support <br />
            <span style={{
              background: 'linear-gradient(135deg, #2563eb 0%, #6366f1 100%)',
              WebkitBackgroundClip: 'text',
              WebkitTextFillColor: 'transparent'
            }}>
              Powered by Multi-Tier Escalation
            </span>
          </h1>

          <p style={{ fontSize: '17px', color: '#475569', maxWidth: '680px', margin: '0 auto 28px auto', lineHeight: '1.6' }}>
            Experience 24/7 grounded support for returns, express shipping, warranty, and duplicate charges. Click any button below to interact or chat with the AI assistant!
          </p>

          <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'center', gap: '14px', flexWrap: 'wrap' }}>
            <button
              onClick={() => openChatWith('What is your return policy and how do I initiate a return?')}
              style={{
                background: 'linear-gradient(135deg, #2563eb 0%, #3b82f6 100%)',
                border: 'none',
                borderRadius: '12px',
                padding: '12px 24px',
                color: '#fff',
                fontSize: '14px',
                fontWeight: 700,
                cursor: 'pointer',
                display: 'flex',
                alignItems: 'center',
                gap: '8px',
                boxShadow: '0 8px 20px rgba(37, 99, 235, 0.25)'
              }}
            >
              <Sparkles size={16} />
              <span>Launch AI Chat Assistant</span>
            </button>

            <button
              onClick={() => setActiveModal('policies')}
              style={{
                background: '#ffffff',
                border: '1px solid #cbd5e1',
                borderRadius: '12px',
                padding: '12px 20px',
                color: '#334155',
                fontSize: '14px',
                fontWeight: 600,
                cursor: 'pointer',
                display: 'flex',
                alignItems: 'center',
                gap: '8px',
                boxShadow: '0 2px 6px rgba(0,0,0,0.03)'
              }}
            >
              <FileText size={16} />
              <span>Explore Store Policies</span>
            </button>

            <button
              onClick={() => setActiveModal('tracker')}
              style={{
                background: '#ffffff',
                border: '1px solid #cbd5e1',
                borderRadius: '12px',
                padding: '12px 20px',
                color: '#334155',
                fontSize: '14px',
                fontWeight: 600,
                cursor: 'pointer',
                display: 'flex',
                alignItems: 'center',
                gap: '8px',
                boxShadow: '0 2px 6px rgba(0,0,0,0.03)'
              }}
            >
              <Truck size={16} />
              <span>Live Order Tracker</span>
            </button>
          </div>
        </div>

        {/* 3 Interactive Policy Cards */}
        <div style={{
          display: 'grid',
          gridTemplateColumns: 'repeat(auto-fit, minmax(280px, 1fr))',
          gap: '24px',
          marginBottom: '60px'
        }}>
          {/* Card 1: 14-Day Returns */}
          <div style={{
            background: '#ffffff',
            border: '1px solid #e2e8f0',
            borderRadius: '16px',
            padding: '24px',
            boxShadow: '0 4px 12px rgba(0, 0, 0, 0.03)',
            display: 'flex',
            flexDirection: 'column',
            justifyContent: 'space-between'
          }}>
            <div>
              <div style={{
                width: '44px',
                height: '44px',
                borderRadius: '12px',
                background: '#eff6ff',
                color: '#2563eb',
                display: 'flex',
                alignItems: 'center',
                justifyContent: 'center',
                marginBottom: '16px'
              }}>
                <RefreshCw size={22} />
              </div>
              <h3 style={{ fontSize: '18px', fontWeight: 700, color: '#0f172a', marginBottom: '8px' }}>14-Day Return Window</h3>
              <p style={{ fontSize: '14px', color: '#475569', lineHeight: '1.5', marginBottom: '16px' }}>
                Unused items in original packaging are eligible for hassle-free returns with refunds credited within 5 to 7 business days.
              </p>
            </div>
            <button
              onClick={() => openChatWith('What is the return window for unused items?')}
              style={{
                background: '#eff6ff',
                border: '1px solid #bfdbfe',
                color: '#1d4ed8',
                borderRadius: '8px',
                padding: '8px 14px',
                fontSize: '12px',
                fontWeight: 600,
                cursor: 'pointer',
                display: 'flex',
                alignItems: 'center',
                justifyContent: 'space-between'
              }}
            >
              <span>Ask AI About Returns</span>
              <ArrowRight size={14} />
            </button>
          </div>

          {/* Card 2: Express Delivery */}
          <div style={{
            background: '#ffffff',
            border: '1px solid #e2e8f0',
            borderRadius: '16px',
            padding: '24px',
            boxShadow: '0 4px 12px rgba(0, 0, 0, 0.03)',
            display: 'flex',
            flexDirection: 'column',
            justifyContent: 'space-between'
          }}>
            <div>
              <div style={{
                width: '44px',
                height: '44px',
                borderRadius: '12px',
                background: '#ecfdf5',
                color: '#059669',
                display: 'flex',
                alignItems: 'center',
                justifyContent: 'center',
                marginBottom: '16px'
              }}>
                <Truck size={22} />
              </div>
              <h3 style={{ fontSize: '18px', fontWeight: 700, color: '#0f172a', marginBottom: '8px' }}>Express 1-2 Day Delivery</h3>
              <p style={{ fontSize: '14px', color: '#475569', lineHeight: '1.5', marginBottom: '16px' }}>
                Orders placed before 2:00 PM local time qualify for express shipping across major metro hubs with automatic tracking sent in 24h.
              </p>
            </div>
            <button
              onClick={() => openChatWith('How fast is express shipping if I place an order before 2 PM?')}
              style={{
                background: '#ecfdf5',
                border: '1px solid #a7f3d0',
                color: '#047857',
                borderRadius: '8px',
                padding: '8px 14px',
                fontSize: '12px',
                fontWeight: 600,
                cursor: 'pointer',
                display: 'flex',
                alignItems: 'center',
                justifyContent: 'space-between'
              }}
            >
              <span>Ask AI About Express Shipping</span>
              <ArrowRight size={14} />
            </button>
          </div>

          {/* Card 3: 2-Hour Order Edits */}
          <div style={{
            background: '#ffffff',
            border: '1px solid #e2e8f0',
            borderRadius: '16px',
            padding: '24px',
            boxShadow: '0 4px 12px rgba(0, 0, 0, 0.03)',
            display: 'flex',
            flexDirection: 'column',
            justifyContent: 'space-between'
          }}>
            <div>
              <div style={{
                width: '44px',
                height: '44px',
                borderRadius: '12px',
                background: '#fffbeb',
                color: '#d97706',
                display: 'flex',
                alignItems: 'center',
                justifyContent: 'center',
                marginBottom: '16px'
              }}>
                <Clock size={22} />
              </div>
              <h3 style={{ fontSize: '18px', fontWeight: 700, color: '#0f172a', marginBottom: '8px' }}>2-Hour Order Modifications</h3>
              <p style={{ fontSize: '14px', color: '#475569', lineHeight: '1.5', marginBottom: '16px' }}>
                Cancel or modify your delivery address directly within 2 hours of placement before processing and dispatching begin.
              </p>
            </div>
            <button
              onClick={() => openChatWith('Can I change my delivery address or cancel my order?')}
              style={{
                background: '#fffbeb',
                border: '1px solid #fde68a',
                color: '#b45309',
                borderRadius: '8px',
                padding: '8px 14px',
                fontSize: '12px',
                fontWeight: 600,
                cursor: 'pointer',
                display: 'flex',
                alignItems: 'center',
                justifyContent: 'space-between'
              }}
            >
              <span>Ask AI About Order Changes</span>
              <ArrowRight size={14} />
            </button>
          </div>
        </div>

        {/* Product Catalog Section */}
        <section id="products-section" style={{ marginBottom: '60px' }}>
          <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: '24px' }}>
            <div>
              <h2 style={{ fontSize: '24px', fontWeight: 800, color: '#0f172a', margin: 0 }}>
                Featured Electronics & Hardware
              </h2>
              <p style={{ fontSize: '13px', color: '#64748b', marginTop: '4px' }}>
                All items covered by 1-Year Limited Manufacturer Warranty and 14-Day Return Policy
              </p>
            </div>
            {searchQuery && (
              <button
                onClick={() => setSearchQuery('')}
                style={{
                  background: '#f1f5f9',
                  border: 'none',
                  borderRadius: '6px',
                  color: '#475569',
                  padding: '4px 10px',
                  fontSize: '12px',
                  cursor: 'pointer'
                }}
              >
                Clear Filter ({filteredProducts.length} results)
              </button>
            )}
          </div>

          <div style={{
            display: 'grid',
            gridTemplateColumns: 'repeat(auto-fit, minmax(280px, 1fr))',
            gap: '20px'
          }}>
            {filteredProducts.map((prod) => (
              <div
                key={prod.id}
                style={{
                  background: '#ffffff',
                  border: '1px solid #e2e8f0',
                  borderRadius: '16px',
                  padding: '20px',
                  display: 'flex',
                  flexDirection: 'column',
                  justifyContent: 'space-between',
                  boxShadow: '0 4px 12px rgba(0,0,0,0.03)',
                  transition: 'transform 0.2s, border-color 0.2s'
                }}
              >
                <div>
                  <div style={{
                    fontSize: '44px',
                    height: '90px',
                    display: 'flex',
                    alignItems: 'center',
                    justifyContent: 'center',
                    background: '#f8fafc',
                    borderRadius: '12px',
                    marginBottom: '16px'
                  }}>
                    {prod.image}
                  </div>
                  <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: '6px' }}>
                    <span style={{ fontSize: '11px', color: '#2563eb', fontWeight: 700, textTransform: 'uppercase' }}>
                      {prod.category}
                    </span>
                    <span style={{ fontSize: '11px', color: '#d97706', fontWeight: 600 }}>
                      ★ {prod.rating}
                    </span>
                  </div>
                  <h4 style={{ fontSize: '16px', fontWeight: 700, color: '#0f172a', margin: '0 0 8px 0', lineHeight: '1.4' }}>
                    {prod.name}
                  </h4>
                  <div style={{ fontSize: '11px', color: '#64748b', display: 'flex', alignItems: 'center', gap: '4px', marginBottom: '14px' }}>
                    <ShieldCheck size={13} color="#10b981" />
                    <span>{prod.warranty}</span>
                  </div>
                </div>

                <div>
                  <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: '12px' }}>
                    <span style={{ fontSize: '20px', fontWeight: 800, color: '#0f172a' }}>
                      ${prod.price.toFixed(2)}
                    </span>
                    <button
                      onClick={() => openChatWith(`Does ${prod.name} come with a 1-year warranty and return policy?`)}
                      style={{
                        background: 'none',
                        border: 'none',
                        color: '#2563eb',
                        fontSize: '11px',
                        cursor: 'pointer',
                        display: 'flex',
                        alignItems: 'center',
                        gap: '2px',
                        textDecoration: 'underline'
                      }}
                    >
                      <HelpCircle size={12} /> Ask AI
                    </button>
                  </div>

                  <button
                    onClick={() => addToCart(prod)}
                    style={{
                      width: '100%',
                      background: 'linear-gradient(135deg, #2563eb 0%, #3b82f6 100%)',
                      border: 'none',
                      borderRadius: '10px',
                      color: '#ffffff',
                      padding: '10px',
                      fontSize: '13px',
                      fontWeight: 700,
                      cursor: 'pointer',
                      display: 'flex',
                      alignItems: 'center',
                      justifyContent: 'center',
                      gap: '6px',
                      boxShadow: '0 4px 12px rgba(37, 99, 235, 0.25)'
                    }}
                  >
                    <ShoppingCart size={15} />
                    <span>Add to Cart</span>
                  </button>
                </div>
              </div>
            ))}
          </div>
        </section>
      </main>

      {/* POLICY EXPLORER MODAL */}
      {activeModal === 'policies' && (
        <div style={{
          position: 'fixed',
          top: 0,
          left: 0,
          right: 0,
          bottom: 0,
          backgroundColor: 'rgba(0, 0, 0, 0.5)',
          backdropFilter: 'blur(8px)',
          display: 'flex',
          alignItems: 'center',
          justifyContent: 'center',
          zIndex: 1000,
          padding: '20px'
        }}>
          <div style={{
            background: '#ffffff',
            border: '1px solid #cbd5e1',
            borderRadius: '20px',
            width: '750px',
            maxWidth: '100%',
            maxHeight: '90vh',
            display: 'flex',
            flexDirection: 'column',
            boxShadow: '0 25px 50px -12px rgba(0, 0, 0, 0.25)'
          }} className="animate-fade-in">
            {/* Modal Header */}
            <div style={{
              padding: '18px 24px',
              borderBottom: '1px solid #e2e8f0',
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'space-between'
            }}>
              <div style={{ display: 'flex', alignItems: 'center', gap: '10px' }}>
                <FileText size={20} color="#2563eb" />
                <div>
                  <h3 style={{ fontSize: '17px', fontWeight: 800, color: '#0f172a', margin: 0 }}>
                    Instant AI Customer Support Policy (POL-2026-V1)
                  </h3>
                  <div style={{ fontSize: '11px', color: '#64748b' }}>7 Grounded Policy Sections</div>
                </div>
              </div>
              <button
                id="btn-close-policies-modal"
                onClick={() => setActiveModal(null)}
                style={{ background: 'none', border: 'none', color: '#64748b', cursor: 'pointer', padding: '4px' }}
                title="Close policies modal"
              >
                <X size={20} />
              </button>
            </div>

            {/* Modal Body */}
            <div style={{ padding: '24px', overflowY: 'auto', display: 'flex', flexDirection: 'column', gap: '16px' }}>
              {/* Section 1 */}
              <div style={{ background: '#f8fafc', padding: '14px 18px', borderRadius: '12px', border: '1px solid #e2e8f0' }}>
                <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '6px' }}>
                  <h4 style={{ fontSize: '14px', fontWeight: 700, color: '#2563eb', margin: 0 }}>Section 1: Refund & Return Policy</h4>
                  <button onClick={() => { setActiveModal(null); openChatWith('What is the refund timeline after return inspection?'); }} style={{ background: '#eff6ff', border: '1px solid #bfdbfe', borderRadius: '6px', color: '#1d4ed8', fontSize: '11px', padding: '3px 8px', cursor: 'pointer' }}>Ask AI</button>
                </div>
                <p style={{ fontSize: '12px', color: '#334155', lineHeight: '1.5', margin: 0 }}>
                  14-day return window from delivery date for unused products. Refunds credited to original payment method in 5-7 business days. High-value refunds &gt; ₹5,000 / $100 USD require supervisor approval.
                </p>
              </div>

              {/* Section 2 */}
              <div style={{ background: '#f8fafc', padding: '14px 18px', borderRadius: '12px', border: '1px solid #e2e8f0' }}>
                <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '6px' }}>
                  <h4 style={{ fontSize: '14px', fontWeight: 700, color: '#059669', margin: 0 }}>Section 2: Shipping & Delivery Tiers</h4>
                  <button onClick={() => { setActiveModal(null); openChatWith('How many days does standard shipping take?'); }} style={{ background: '#ecfdf5', border: '1px solid #a7f3d0', borderRadius: '6px', color: '#047857', fontSize: '11px', padding: '3px 8px', cursor: 'pointer' }}>Ask AI</button>
                </div>
                <p style={{ fontSize: '12px', color: '#334155', lineHeight: '1.5', margin: 0 }}>
                  Standard (3-5 days), Express (1-2 days for orders before 2:00 PM), International (7-14 days). Automated tracking dispatched within 24 hours.
                </p>
              </div>

              {/* Section 3 */}
              <div style={{ background: '#f8fafc', padding: '14px 18px', borderRadius: '12px', border: '1px solid #e2e8f0' }}>
                <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '6px' }}>
                  <h4 style={{ fontSize: '14px', fontWeight: 700, color: '#d97706', margin: 0 }}>Section 3: Payment & Duplicate Charges</h4>
                  <button onClick={() => { setActiveModal(null); openChatWith('I was charged twice on my card, what is the procedure?'); }} style={{ background: '#fffbeb', border: '1px solid #fde68a', borderRadius: '6px', color: '#b45309', fontSize: '11px', padding: '3px 8px', cursor: 'pointer' }}>Ask AI</button>
                </div>
                <p style={{ fontSize: '12px', color: '#334155', lineHeight: '1.5', margin: 0 }}>
                  Accepts Visa, Mastercard, RuPay, UPI, Net Banking. Duplicate charges routed directly to Billing Support with Bank Reference/UTR verification.
                </p>
              </div>

              {/* Section 4 */}
              <div style={{ background: '#f8fafc', padding: '14px 18px', borderRadius: '12px', border: '1px solid #e2e8f0' }}>
                <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '6px' }}>
                  <h4 style={{ fontSize: '14px', fontWeight: 700, color: '#dc2626', margin: 0 }}>Section 4: Account Security & Incident Escalation</h4>
                  <button onClick={() => { setActiveModal(null); openChatWith('My account was hacked and unauthorized charges occurred!'); }} style={{ background: '#fef2f2', border: '1px solid #fecaca', borderRadius: '6px', color: '#991b1b', fontSize: '11px', padding: '3px 8px', cursor: 'pointer' }}>Ask AI</button>
                </div>
                <p style={{ fontSize: '12px', color: '#334155', lineHeight: '1.5', margin: 0 }}>
                  Self-service 15-minute OTP reset. Security incidents trigger emergency lockout and immediate escalation to Security Operations (Critical Priority).
                </p>
              </div>

              {/* Section 5 & 6 */}
              <div style={{ background: '#f8fafc', padding: '14px 18px', borderRadius: '12px', border: '1px solid #e2e8f0' }}>
                <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '6px' }}>
                  <h4 style={{ fontSize: '14px', fontWeight: 700, color: '#7c3aed', margin: 0 }}>Section 5 & 6: Warranty & 7 Escalation Protocols</h4>
                  <button onClick={() => { setActiveModal(null); openChatWith('What should I do for error ERR-401?'); }} style={{ background: '#f3e8ff', border: '1px solid #ddd6fe', borderRadius: '6px', color: '#6b21a8', fontSize: '11px', padding: '3px 8px', cursor: 'pointer' }}>Ask AI</button>
                </div>
                <p style={{ fontSize: '12px', color: '#334155', lineHeight: '1.5', margin: 0 }}>
                  1-Year limited hardware warranty. Strict multi-tier routing (Low Confidence &lt; 75%, Security Breaches, Refunds &gt; 5000, Persistent Bugs ERR-401, Outages).
                </p>
              </div>
            </div>
          </div>
        </div>
      )}

      {/* ORDER TRACKER MODAL */}
      {activeModal === 'tracker' && (
        <div style={{
          position: 'fixed',
          top: 0,
          left: 0,
          right: 0,
          bottom: 0,
          backgroundColor: 'rgba(0, 0, 0, 0.5)',
          backdropFilter: 'blur(8px)',
          display: 'flex',
          alignItems: 'center',
          justifyContent: 'center',
          zIndex: 1000,
          padding: '20px'
        }}>
          <div style={{
            background: '#ffffff',
            border: '1px solid #cbd5e1',
            borderRadius: '20px',
            width: '580px',
            maxWidth: '100%',
            boxShadow: '0 25px 50px -12px rgba(0, 0, 0, 0.25)'
          }} className="animate-fade-in">
            <div style={{
              padding: '18px 24px',
              borderBottom: '1px solid #e2e8f0',
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'space-between'
            }}>
              <div style={{ display: 'flex', alignItems: 'center', gap: '10px' }}>
                <Truck size={20} color="#059669" />
                <h3 style={{ fontSize: '17px', fontWeight: 800, color: '#0f172a', margin: 0 }}>
                  Live Order Tracker
                </h3>
              </div>
              <button
                id="btn-close-tracker-modal"
                onClick={() => setActiveModal(null)}
                style={{ background: 'none', border: 'none', color: '#64748b', cursor: 'pointer', padding: '4px' }}
                title="Close tracker modal"
              >
                <X size={20} />
              </button>
            </div>

            <div style={{ padding: '24px' }}>
              <div style={{ display: 'flex', gap: '8px', marginBottom: '20px' }}>
                <input
                  type="text"
                  value={orderIdInput}
                  onChange={(e) => setOrderIdInput(e.target.value)}
                  placeholder="Enter Order ID (e.g. NC-98214)"
                  style={{
                    flex: 1,
                    background: '#f8fafc',
                    border: '1px solid #cbd5e1',
                    borderRadius: '10px',
                    padding: '10px 14px',
                    color: '#0f172a',
                    fontSize: '13px'
                  }}
                />
                <button
                  onClick={() => {
                    setSearchedOrder({
                      id: orderIdInput || 'NC-98214',
                      item: 'NovaSound Pro Wireless ANC Headphones',
                      status: 'In Transit',
                      tier: 'Express Shipping (1-2 Days)',
                      estimatedDelivery: 'Tomorrow by 4:00 PM',
                      address: '452 Innovation Blvd, Suite 300'
                    });
                  }}
                  style={{
                    background: '#059669',
                    border: 'none',
                    borderRadius: '10px',
                    color: '#fff',
                    padding: '10px 16px',
                    fontWeight: 700,
                    cursor: 'pointer'
                  }}
                >
                  Track
                </button>
              </div>

              {searchedOrder && (
                <div style={{ background: '#f8fafc', borderRadius: '14px', padding: '18px', border: '1px solid #e2e8f0' }}>
                  <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: '12px' }}>
                    <div>
                      <div style={{ fontSize: '11px', color: '#64748b', textTransform: 'uppercase' }}>Order Reference</div>
                      <div style={{ fontSize: '15px', fontWeight: 800, color: '#0f172a' }}>{searchedOrder.id}</div>
                    </div>
                    <span style={{
                      background: '#ecfdf5',
                      color: '#047857',
                      border: '1px solid #a7f3d0',
                      borderRadius: '8px',
                      padding: '4px 10px',
                      fontSize: '12px',
                      fontWeight: 700,
                      height: 'fit-content'
                    }}>
                      {searchedOrder.status}
                    </span>
                  </div>

                  <div style={{ fontSize: '13px', color: '#334155', marginBottom: '6px' }}>
                    <strong>Item:</strong> {searchedOrder.item}
                  </div>
                  <div style={{ fontSize: '13px', color: '#334155', marginBottom: '6px' }}>
                    <strong>Shipping Tier:</strong> {searchedOrder.tier}
                  </div>
                  <div style={{ fontSize: '13px', color: '#334155', marginBottom: '14px' }}>
                    <strong>Estimated Arrival:</strong> {searchedOrder.estimatedDelivery}
                  </div>

                  <button
                    onClick={() => {
                      setActiveModal(null);
                      openChatWith(`Where is my order ${searchedOrder.id} and when will it arrive?`);
                    }}
                    style={{
                      width: '100%',
                      background: '#eff6ff',
                      border: '1px solid #bfdbfe',
                      borderRadius: '8px',
                      color: '#1d4ed8',
                      padding: '10px',
                      fontSize: '13px',
                      fontWeight: 700,
                      cursor: 'pointer',
                      display: 'flex',
                      alignItems: 'center',
                      justifyContent: 'center',
                      gap: '8px'
                    }}
                  >
                    <Sparkles size={14} />
                    <span>Ask AI Assistant to Track Live</span>
                  </button>
                </div>
              )}
            </div>
          </div>
        </div>
      )}

      {/* SHOPPING CART MODAL */}
      {activeModal === 'cart' && (
        <div style={{
          position: 'fixed',
          top: 0,
          left: 0,
          right: 0,
          bottom: 0,
          backgroundColor: 'rgba(0, 0, 0, 0.5)',
          backdropFilter: 'blur(8px)',
          display: 'flex',
          alignItems: 'center',
          justifyContent: 'center',
          zIndex: 1000,
          padding: '20px'
        }}>
          <div style={{
            background: '#ffffff',
            border: '1px solid #cbd5e1',
            borderRadius: '20px',
            width: '520px',
            maxWidth: '100%',
            boxShadow: '0 25px 50px -12px rgba(0, 0, 0, 0.25)'
          }} className="animate-fade-in">
            <div style={{
              padding: '18px 24px',
              borderBottom: '1px solid #e2e8f0',
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'space-between'
            }}>
              <div style={{ display: 'flex', alignItems: 'center', gap: '10px' }}>
                <ShoppingCart size={20} color="#2563eb" />
                <h3 style={{ fontSize: '17px', fontWeight: 800, color: '#0f172a', margin: 0 }}>
                  Your Shopping Cart
                </h3>
              </div>
              <button
                id="btn-close-cart-modal"
                onClick={() => setActiveModal(null)}
                style={{ background: 'none', border: 'none', color: '#64748b', cursor: 'pointer', padding: '4px' }}
                title="Close cart modal"
              >
                <X size={20} />
              </button>
            </div>

            <div style={{ padding: '24px' }}>
              {cartItems.length === 0 ? (
                <div style={{ textAlign: 'center', color: '#64748b', padding: '30px 0' }}>
                  Your cart is empty.
                </div>
              ) : (
                <div style={{ display: 'flex', flexDirection: 'column', gap: '12px', marginBottom: '20px' }}>
                  {cartItems.map((item, idx) => (
                    <div
                      key={idx}
                      style={{
                        display: 'flex',
                        alignItems: 'center',
                        justifyContent: 'space-between',
                        background: '#f8fafc',
                        border: '1px solid #e2e8f0',
                        padding: '12px 16px',
                        borderRadius: '12px'
                      }}
                    >
                      <div style={{ display: 'flex', alignItems: 'center', gap: '12px' }}>
                        <span style={{ fontSize: '24px' }}>{item.product.image}</span>
                        <div>
                          <div style={{ fontSize: '14px', fontWeight: 700, color: '#0f172a' }}>
                            {item.product.name}
                          </div>
                          <div style={{ fontSize: '12px', color: '#64748b' }}>
                            Qty: {item.quantity} × ${item.product.price.toFixed(2)}
                          </div>
                        </div>
                      </div>
                      <div style={{ fontSize: '14px', fontWeight: 800, color: '#2563eb' }}>
                        ${(item.product.price * item.quantity).toFixed(2)}
                      </div>
                    </div>
                  ))}

                  <div style={{
                    display: 'flex',
                    justifyContent: 'space-between',
                    padding: '14px 0',
                    borderTop: '1px solid #e2e8f0',
                    fontSize: '16px',
                    fontWeight: 800,
                    color: '#0f172a'
                  }}>
                    <span>Total Amount:</span>
                    <span>${cartTotal.toFixed(2)}</span>
                  </div>

                  <div style={{
                    background: '#ecfdf5',
                    border: '1px solid #a7f3d0',
                    borderRadius: '8px',
                    padding: '8px 12px',
                    fontSize: '11px',
                    color: '#047857',
                    display: 'flex',
                    alignItems: 'center',
                    gap: '6px'
                  }}>
                    <ShieldCheck size={14} />
                    <span>Eligible for 14-Day Hassle-Free Returns & 1-Year Warranty</span>
                  </div>

                  <button
                    onClick={() => {
                      alert('Order placed successfully! Order ID: NC-99120. Tracking details will be dispatched within 24 hours.');
                      setCartItems([]);
                      setActiveModal(null);
                    }}
                    style={{
                      width: '100%',
                      background: 'linear-gradient(135deg, #10b981 0%, #059669 100%)',
                      border: 'none',
                      borderRadius: '10px',
                      color: '#ffffff',
                      padding: '12px',
                      fontSize: '14px',
                      fontWeight: 700,
                      cursor: 'pointer',
                      marginTop: '8px',
                      boxShadow: '0 4px 12px rgba(16, 185, 129, 0.3)'
                    }}
                  >
                    Proceed to Checkout (${cartTotal.toFixed(2)})
                  </button>
                </div>
              )}
            </div>
          </div>
        </div>
      )}

      {/* Auth Modal */}
      <AuthModal
        isOpen={isAuthModalOpen}
        onClose={() => setIsAuthModalOpen(false)}
        onSuccess={(user) => {
          setCurrentUser(user);
          localStorage.setItem('novacart_customer_session', JSON.stringify(user));
        }}
      />

      {/* Floating Chat Widget (50% Bottom Screen Height + Recent Chats Left Sidebar) */}
      <ChatWidget
        externalQuery={chatTriggerQuery}
        isOpenControlled={isChatOpen}
        onCloseControlled={() => setIsChatOpen(false)}
        currentUser={currentUser}
        onOpenAuthModal={() => setIsAuthModalOpen(true)}
        onSignOut={() => {
          setCurrentUser(null);
          localStorage.removeItem('novacart_customer_session');
        }}
      />
    </div>
  );
}
