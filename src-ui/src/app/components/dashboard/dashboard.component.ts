import { DatePipe, DecimalPipe } from '@angular/common'
import { HttpClient } from '@angular/common/http'
import { Component, inject, OnInit, signal } from '@angular/core'
import { RouterModule } from '@angular/router'
import { Document } from 'src/app/data/document'
import { Results } from 'src/app/data/results'
import { IfPermissionsDirective } from 'src/app/directives/if-permissions.directive'
import { environment } from 'src/environments/environment'
import { ComponentWithPermissions } from '../with-permissions/with-permissions.component'
import { UploadFileWidgetComponent } from './widgets/upload-file-widget/upload-file-widget.component'

interface DashboardStatistics {
  documents_total?: number
  documents_inbox?: number
  tag_count?: number
}

@Component({
  selector: 'pngx-dashboard',
  templateUrl: './dashboard.component.html',
  styleUrls: ['./dashboard.component.scss'],
  imports: [DatePipe, DecimalPipe, RouterModule, IfPermissionsDirective, UploadFileWidgetComponent],
})
export class DashboardComponent extends ComponentWithPermissions implements OnInit {
  private http = inject(HttpClient)
  stats = signal<DashboardStatistics | null>(null)
  documents = signal<Document[]>([])
  documentsLoading = signal(true)
  documentsError = signal(false)

  displayName(doc: Document): string {
    const readable = [doc.title, doc.original_file_name].find(
      value => value && !/^[a-f0-9]{64}(?:\.[a-z0-9]+)?$/i.test(value.trim())
    )
    return readable || `Dokument #${doc.id}`
  }

  ngOnInit(): void {
    this.http.get<DashboardStatistics>(`${environment.apiBaseUrl}statistics/`).subscribe({
      next: value => this.stats.set(value),
      error: () => this.stats.set(null),
    })
    this.http.get<Results<Document>>(`${environment.apiBaseUrl}documents/?page_size=8&ordering=-added`).subscribe({
      next: value => { this.documents.set(value.results); this.documentsLoading.set(false) },
      error: () => { this.documentsError.set(true); this.documentsLoading.set(false) },
    })
  }
}
