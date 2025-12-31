/**
 * Animated Stats Component
 * Count-up animations for homepage statistics
 */

import React, { useEffect, useState } from 'react';
import { motion, useInView, useMotionValue, useSpring } from 'framer-motion';
import { Users, DollarSign, Briefcase, Star } from 'lucide-react';

interface StatProps {
  end: number;
  duration?: number;
  prefix?: string;
  suffix?: string;
  decimals?: number;
}

const AnimatedNumber: React.FC<StatProps> = ({
  end,
  duration = 2,
  prefix = '',
  suffix = '',
  decimals = 0
}) => {
  const ref = React.useRef<HTMLSpanElement>(null);
  const isInView = useInView(ref, { once: true, margin: "-100px" });
  const motionValue = useMotionValue(0);
  const springValue = useSpring(motionValue, { duration: duration * 1000 });
  const [displayValue, setDisplayValue] = useState('0');

  useEffect(() => {
    if (isInView) {
      motionValue.set(end);
    }
  }, [isInView, end, motionValue]);

  useEffect(() => {
    const unsubscribe = springValue.on('change', (latest) => {
      const formatted = latest.toFixed(decimals);
      setDisplayValue(formatted);
    });
    return unsubscribe;
  }, [springValue, decimals]);

  return (
    <span ref={ref}>
      {prefix}{displayValue}{suffix}
    </span>
  );
};

interface Stat {
  icon: React.ElementType;
  value: number;
  prefix?: string;
  suffix?: string;
  decimals?: number;
  label: string;
  color: string;
}

const stats: Stat[] = [
  {
    icon: Users,
    value: 10000,
    suffix: '+',
    label: 'Homeowners Helped',
    color: 'text-primary-600'
  },
  {
    icon: DollarSign,
    value: 2.5,
    prefix: '$',
    suffix: 'M',
    decimals: 1,
    label: 'Total Savings',
    color: 'text-success-600'
  },
  {
    icon: Briefcase,
    value: 50000,
    suffix: '+',
    label: 'Projects Completed',
    color: 'text-blue-600'
  },
  {
    icon: Star,
    value: 4.9,
    suffix: '/5',
    decimals: 1,
    label: 'Average Rating',
    color: 'text-yellow-600'
  }
];

export const AnimatedStats: React.FC = () => {
  return (
    <section className="py-12 bg-gradient-to-br from-cream-200 to-cream-300 border-y border-cream-400">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <div className="grid grid-cols-2 lg:grid-cols-4 gap-8">
          {stats.map((stat, index) => (
            <motion.div
              key={stat.label}
              initial={{ opacity: 0, y: 20 }}
              whileInView={{ opacity: 1, y: 0 }}
              viewport={{ once: true, margin: "-100px" }}
              transition={{ duration: 0.5, delay: index * 0.1 }}
              className="text-center"
            >
              {/* Icon */}
              <div className="inline-flex items-center justify-center w-12 h-12 rounded-full bg-white shadow-md mb-4">
                <stat.icon className={`w-6 h-6 ${stat.color}`} />
              </div>

              {/* Animated Number */}
              <div className={`text-4xl lg:text-5xl font-bold ${stat.color} mb-2`}>
                <AnimatedNumber
                  end={stat.value}
                  prefix={stat.prefix}
                  suffix={stat.suffix}
                  decimals={stat.decimals}
                  duration={2}
                />
              </div>

              {/* Label */}
              <p className="text-sm lg:text-base text-slate-600 font-medium">
                {stat.label}
              </p>
            </motion.div>
          ))}
        </div>
      </div>
    </section>
  );
};

export default AnimatedStats;

