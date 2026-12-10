class TMConfig:

    title = u'Développement d’un agent IA auto-hébergé pour la planification intelligente de l’agenda d’un étudiant'
    first_name = 'Thiago'
    last_name = 'Larderaz'
    author = f'{first_name} {last_name}'
    year = u'2027'
    month = u'Janvier'
    seminary_title = u'Développement d’un agent IA souverain'
    tutor = u"Cédric Donner"
    release = "Version intermédiaire"
    repository_url = "https://github.com/thiagoldz/sphinx-tm-template"

    @classmethod
    def date(cls):
        return cls.month + " " + cls.year

tmconfig = TMConfig()