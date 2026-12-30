from flask import Flask, render_template

def create_app():
    app = Flask(__name__)

    @app.route('/')
    def index():
        return render_template('index.html')

    @app.route('/about')
    def about():
        return render_template('about.html')

    @app.route('/skills')
    def skills():
        return render_template('skills.html')

    @app.route('/projects')
    def projects():
        projects_data = [
            {
                'title': 'Local Business Websites',
                'description': 'I built five websites with one shared TypeScript library. '
                               'Try a service request, compare a landscaping project or plan a stay for your dog. '
                               'All five businesses are fictional and requests are simulated.',
                'tech_stack': ['TypeScript', 'HTML & CSS', 'Playwright', 'GitHub Actions'],
                'notes': 'Each site has its own configuration, visual design and Git history. '
                         'The shared library validates the content and generates static pages. '
                         'The demos run entirely in your browser.',
                'demos': [
                    ('automotive', 'Torque Ridge', 'Diesel & auto repair'),
                    ('home-services', 'Bluebird Air', 'Heating & cooling'),
                    ('contractors', 'Stone & Sedge', 'Landscape design'),
                    ('appointments', 'Wagglewood', 'Dog care & boarding'),
                    ('storefront', 'Daybreak', 'Coffee & bakery'),
                ],
            },
            # Add more projects here
        ]
        return render_template('projects.html', projects = projects_data)

    @app.route('/resume')
    def resume():
        return render_template('resume.html')

    @app.route('/contact')
    def contact():
        return render_template('contact.html')

    return app

if __name__ == '__main__':
    app = create_app()
    app.run(debug=True)
