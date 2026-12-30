import { useState, type FormEvent } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { Alert } from '../components/ui/Alert';
import { Button } from '../components/ui/Button';
import { Card, CardContent } from '../components/ui/Card';
import { Input } from '../components/ui/Input';
import { api, messageErreur } from '../lib/api';

/** Formulaire public de création d'un compte client. */
export function Inscription() {
  const navigate = useNavigate();
  const [nomComplet, setNomComplet] = useState('');
  const [email, setEmail] = useState('');
  const [motDePasse, setMotDePasse] = useState('');
  const [erreur, setErreur] = useState<string | null>(null);
  const [enCours, setEnCours] = useState(false);

  const onSubmit = async (event: FormEvent) => {
    event.preventDefault();
    setErreur(null);
    setEnCours(true);
    try {
      await api.register({
        full_name: nomComplet.trim(),
        email: email.trim(),
        password: motDePasse,
      });
      navigate('/connexion', {
        replace: true,
        state: { message: 'Votre compte client a été créé. Vous pouvez vous connecter.' },
      });
    } catch (error: unknown) {
      setErreur(messageErreur(error));
    } finally {
      setEnCours(false);
    }
  };

  return (
    <div className="flex min-h-screen items-center justify-center bg-slate-100 p-4">
      <div className="w-full max-w-md space-y-4">
        <div className="text-center">
          <span className="mx-auto mb-3 flex h-12 w-12 items-center justify-center rounded-xl bg-brand-600 text-lg font-bold text-white">
            Ch
          </span>
          <h1 className="text-xl font-semibold text-slate-800">
            Créer un compte client
          </h1>
          <p className="text-sm text-slate-500">
            Inscrivez-vous pour accéder à votre espace client.
          </p>
        </div>

        <Card>
          <CardContent>
            <form onSubmit={onSubmit} className="space-y-4">
              {erreur && <Alert variant="error" title="Inscription impossible">{erreur}</Alert>}

              <Input
                label="Nom complet"
                name="full_name"
                type="text"
                autoComplete="name"
                maxLength={120}
                required
                value={nomComplet}
                onChange={(event) => setNomComplet(event.target.value)}
                placeholder="Votre nom"
              />
              <Input
                label="Adresse e-mail"
                name="email"
                type="email"
                autoComplete="email"
                required
                value={email}
                onChange={(event) => setEmail(event.target.value)}
                placeholder="vous@exemple.fr"
              />
              <Input
                label="Mot de passe"
                name="password"
                type="password"
                autoComplete="new-password"
                minLength={8}
                maxLength={256}
                required
                value={motDePasse}
                onChange={(event) => setMotDePasse(event.target.value)}
                aide="8 caractères minimum."
              />

              <Button type="submit" loading={enCours} className="w-full">
                Créer mon compte
              </Button>
            </form>

            <p className="mt-4 text-center text-sm text-slate-600">
              Vous avez déjà un compte ?{' '}
              <Link to="/connexion" className="font-medium text-brand-700 hover:underline">
                Se connecter
              </Link>
            </p>
          </CardContent>
        </Card>
      </div>
    </div>
  );
}
