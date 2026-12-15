export type PosterTemplate = {
  id: string;
  name: string;
  description: string;
  accent: string;
};

export type Invitation = {
  email: string;
  name: string;
  templates: PosterTemplate[];
  event: {
    name: string;
    date: string;
    location: string;
    tagline: string;
  };
  completed: boolean;
  poster_url: string | null;
};
