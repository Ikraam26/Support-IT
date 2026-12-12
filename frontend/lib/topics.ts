// Sujets fréquents : affichés dans le panneau gauche et sur l'écran d'accueil.
export type Topic = { id: string; label: string; hint: string; message: string };

export const TOPICS: Topic[] = [
  {
    id: "vpn",
    label: "Connexion VPN",
    hint: "Impossible de se connecter",
    message: "Je n'arrive pas à me connecter au VPN.",
  },
  {
    id: "password",
    label: "Mot de passe",
    hint: "Oubli ou compte bloqué",
    message: "J'ai oublié mon mot de passe et mon compte est bloqué.",
  },
  {
    id: "email",
    label: "Messagerie",
    hint: "Emails non reçus ou non envoyés",
    message: "Ma messagerie ne fonctionne plus, je ne reçois plus d'emails.",
  },
  {
    id: "software",
    label: "Installation logicielle",
    hint: "Erreur à l'installation",
    message: "Je n'arrive pas à installer un logiciel, l'installation échoue.",
  },
  {
    id: "network",
    label: "Réseau",
    hint: "Connexion lente ou coupée",
    message: "Ma connexion réseau ne fonctionne pas.",
  },
];
