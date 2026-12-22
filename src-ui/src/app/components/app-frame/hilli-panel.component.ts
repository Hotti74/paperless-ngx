import { Component, inject, signal } from '@angular/core'
import { HttpClient } from '@angular/common/http'
import { FormsModule } from '@angular/forms'
import { Router } from '@angular/router'

@Component({
  selector: 'pngx-hilli-panel',
  standalone: true,
  imports: [FormsModule],
  template: `
    <button class="hilli-toggle" type="button" (click)="open.set(!open())" [attr.aria-expanded]="open()" aria-controls="hilli-panel">✦ Hilli</button>
    @if (open()) {
      <aside id="hilli-panel" class="hilli-panel" aria-label="Hilli Chat">
        <header><span class="hilli-mark">✦</span><div><strong>Hilli</strong><small>hotti-ai-network · Paperless</small></div><button type="button" (click)="open.set(false)" aria-label="Chat schließen">×</button></header>
        <div class="hilli-messages" role="log" aria-live="polite">
          @if (messages().length === 0) { <p class="hilli-empty">Frag Hilli zu deiner Arbeit in Paperless. Auf einer Dokumentseite wird dessen Titel als Kontext übergeben.</p> }
          @for (item of messages(); track item.id) { <p [class.mine]="item.role === 'user'">{{ item.text }}</p> }
        </div>
        <form (submit)="send($event)">
          <label for="hilli-input" class="visually-hidden">Nachricht an Hilli</label>
          <input id="hilli-input" name="message" [(ngModel)]="draft" [disabled]="busy()" placeholder="Nachricht an Hilli …" autocomplete="off" />
          <button type="submit" [disabled]="busy() || !draft.trim()" aria-label="Senden">↑</button>
        </form>
      </aside>
    }
  `,
  styleUrl: './hilli-panel.component.scss',
})
export class HilliPanelComponent {
  private http = inject(HttpClient)
  private router = inject(Router)
  open = signal(true)
  busy = signal(false)
  messages = signal<{ id: number; role: 'user' | 'assistant'; text: string }[]>([])
  draft = ''
  private nextId = 0

  send(event: Event): void {
    event.preventDefault()
    const message = this.draft.trim()
    if (!message || this.busy()) return
    this.messages.update(items => [...items, { id: ++this.nextId, role: 'user', text: message }])
    this.draft = ''
    this.busy.set(true)
    const match = this.router.url.match(/^\/documents\/(\d+)/)
    const body = { message, ...(match ? { document_id: Number(match[1]) } : {}) }
    this.http.post<{ reply: string }>('/api/hilli/chat/', body).subscribe({
      next: result => this.addReply(result.reply),
      error: error => this.addReply(error.status === 503 ? 'Hilli ist noch nicht verbunden. Der Server-Endpunkt muss konfiguriert werden.' : 'Hilli ist derzeit nicht erreichbar.'),
    })
  }

  private addReply(text: string): void {
    this.messages.update(items => [...items, { id: ++this.nextId, role: 'assistant', text }])
    this.busy.set(false)
  }
}
