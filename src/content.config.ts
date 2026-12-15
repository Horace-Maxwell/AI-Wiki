import { defineCollection } from 'astro:content';
import { glob } from 'astro/loaders';
import { z } from 'astro/zod';
const articles = defineCollection({
  loader: glob({ pattern: '**/*.mdx', base: './src/content/articles' }),
  schema: z.object({
    topic: z.string(),
    locale: z.enum(['zh', 'en']),
    title: z.string(),
    description: z.string(),
    kind: z.enum(['concept', 'history', 'engineering']),
    level: z.enum(['beginner', 'intermediate', 'advanced']),
    sources: z.array(z.string()).min(2),
    version: z.number().int().positive().default(1),
    review: z.enum(['written', 'checked']).default('written'),
    reviewedAt: z.string().optional(),
    reviewRecord: z.string().optional(),
    reviewMethod: z.string().default('Original exposition; editorial verification pending.'),
    lab: z.string().optional(),
  }),
});
const lessons = defineCollection({
  loader: glob({ pattern: '**/*.mdx', base: './src/content/lessons' }),
  schema: z.object({ description: z.string(), remember: z.array(z.string()).min(2).max(4) }),
});
export const collections = { articles, lessons };
