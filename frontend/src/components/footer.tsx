import './footer.css'

export default function Footer() {
  return (
    <footer id="unife-footer">
      <div className="unife-footer-container">
        <div className="unife-footer-columns">
          <div id="unife-footer-logo">
            <a
              id="footer-logo"
              title="Università degli Studi di Ferrara"
              href="https://www.unife.it/it"
            >
              <img
                src="https://www.unife.it/it/++plone++unife.plonetheme/logo_footer.png"
                alt="Logo Università degli Studi di Ferrara"
              />
              <span>
                Università
                <br />
                degli Studi
                <br />
                di Ferrara
              </span>
            </a>
          </div>

          <div id="unife-footer-contacts">1
            <h4>
              <a href="https://www.unife.it/it/contatti">Contatti</a>
            </h4>
            <p>Tel. +39 0532 293111</p>
            <p>Fax. +39 0532 293031</p>
            <p>
              <a href="https://www.unife.it/it/pec">PEC</a>
            </p>
          </div>

          <div id="unife-footer-links">
            <h4>Links</h4>
            <ul>
              <li>
                <a href="https://www.unife.it/it/accessibility-info">Accessibilità</a>
              </li>
              <li>
                <a href="https://www.unife.it/it/privacy">Protezione dati personali</a>
              </li>
              <li>
                <a href="https://www.unife.it/it/informativa-cookie">Cookies</a>
              </li>
            </ul>
          </div>
        </div>

        <hr />

        <div id="unife-footer-credits">
          <span>Copyright © 2026, Università di Ferrara</span>
        </div>
      </div>
    </footer>
  )
}
